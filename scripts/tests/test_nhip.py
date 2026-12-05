"""Pacing: finding dead air and cutting it without breaking the scene.

Run from scripts/:  DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python3 -m pytest tests -q
"""

from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from chibi import audio  # noqa: E402
from chibi.backgrounds import plaza  # noqa: E402
from chibi.cast import CAST  # noqa: E402
from chibi.kiem_tra import check_scene  # noqa: E402
from chibi.motion import Expr, Walk  # noqa: E402
from chibi.nhip import TimeMap, busy_at, find_idle, plan_cuts, tighten, tighten_auto  # noqa: E402
from chibi.scene import Actor, CamKey, Decor, Scene, Title, Voice  # noqa: E402


def _clip(tmp_path: Path, sec: float = 1.0) -> str:
    t = np.arange(int(sec * audio.SR)) / audio.SR
    p = tmp_path / "line.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(audio.SR)
        w.writeframes((np.sin(2 * np.pi * 220 * t) * 0.4 * 32767).astype(np.int16).tobytes())
    return str(p)


def _scene(**kw) -> Scene:  # noqa: ANN003
    """Walk 0-1 s, stand still 1-4 s, walk 4-5 s."""
    kid = Actor("kid", CAST["cau_be"], x=2.0).do(Walk(0.0, dur=1.0, dx=1.0), Walk(4.0, dur=1.0, dx=1.0))
    return Scene(duration=6.0, background=plaza, actors=[kid], **kw)


@pytest.mark.unit
def test_time_map_removes_cuts_and_maps_back() -> None:
    m = TimeMap([(2.0, 3.0), (5.0, 5.5)])
    assert m(1.0) == 1.0 and m(2.5) == 2.0 and m(4.0) == 3.0 and m(6.0) == pytest.approx(4.5)
    for u in (0.5, 1.9, 2.4, 3.9, 4.2):
        assert m(m.back(u)) == pytest.approx(u)
    with pytest.raises(ValueError):
        TimeMap([(1.0, 3.0), (2.0, 4.0)])


@pytest.mark.unit
def test_standing_still_is_idle_but_walking_is_not() -> None:
    idle = find_idle(_scene())
    assert len(idle) == 2  # the pause in the middle and the end of the film
    a, b = idle[0]
    assert a == pytest.approx(1.0, abs=0.1) and b == pytest.approx(4.0, abs=0.1)


@pytest.mark.unit
def test_a_line_or_a_face_change_counts_as_busy(tmp_path: Path) -> None:
    sc = _scene(voices=[Voice(2.0, _clip(tmp_path))])
    assert busy_at(sc, 2.5)
    sc.actors[0].do(Expr(3.5, expr="vui"))
    assert busy_at(sc, 3.45)


@pytest.mark.unit
def test_slow_camera_drift_is_not_busy_but_a_move_is() -> None:
    drift = _scene(cam_keys=[CamKey(0.0, 3.0, zoom=0.80), CamKey(6.0, 3.0, zoom=0.82)])
    assert not busy_at(drift, 2.5)
    move = _scene(cam_keys=[CamKey(2.0, 3.0), CamKey(3.0, 5.0)])
    assert busy_at(move, 2.5)


@pytest.mark.unit
def test_cuts_keep_a_reaction_beat_and_end_hold() -> None:
    (a, b), (ea, eb) = plan_cuts(_scene(), lead=0.5, end_hold=0.5)  # last move ends at 5.0
    assert a == pytest.approx(1.5, abs=0.1) and b <= 4.0 - 0.15
    assert eb == 6.0 and ea == pytest.approx(5.5, abs=0.1)
    assert len(plan_cuts(_scene(), end_hold=1.0)) == 1, "the film already ends 1 s after the last move"


@pytest.mark.unit
def test_tighten_shifts_everything_after_the_cut(tmp_path: Path) -> None:
    seen = []
    sign = Decor(4.2, 5.8, lambda sc, t: seen.append(t) or "<g/>")
    sc = _scene(voices=[Voice(4.5, _clip(tmp_path, 0.5))], decor=[sign])
    out = tighten(sc, [(1.5, 3.5)])
    assert out.duration == pytest.approx(4.0)
    assert out.voices[0].t == pytest.approx(2.5)
    walk2 = out.actors[0].actions[1]
    assert walk2.start == pytest.approx(2.0) and walk2.dur == pytest.approx(1.0)
    assert out.decor[0].t0 == pytest.approx(2.2)
    out.frame_svg(2.6)
    assert seen and seen[-1] == pytest.approx(4.6), "decor drawers still get the old time"
    assert check_scene(out) == []


@pytest.mark.unit
def test_tighten_refuses_to_cut_through_a_line(tmp_path: Path) -> None:
    sc = _scene(voices=[Voice(2.0, _clip(tmp_path))])
    with pytest.raises(ValueError, match="thoại"):
        tighten(sc, [(2.5, 3.5)])


@pytest.mark.integration
def test_auto_tighten_shortens_and_still_passes_checks() -> None:
    out = tighten_auto(_scene(), lead=0.4)
    assert 3.5 < out.duration < 5.0
    assert check_scene(out) == []
    assert find_idle(out, min_len=1.5) == []


@pytest.mark.unit
def test_a_title_card_or_a_busy_insert_is_not_dead_air() -> None:
    titled = _scene(titles=[Title(1.0, 3.0, "HELLO")])
    assert not busy_at(_scene(), 2.0) and busy_at(titled, 2.0)
    insert = _scene(decor=[Decor(1.0, 4.0, lambda sc, t: "", screen=True, busy=True)])
    assert busy_at(insert, 2.5)
    assert plan_cuts(insert) == [] and plan_cuts(titled) == []
    still = _scene(decor=[Decor(0.0, 6.0, lambda sc, t: "")])      # plain set piece: still dead air
    assert plan_cuts(still) != []
