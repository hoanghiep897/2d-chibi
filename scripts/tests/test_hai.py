"""Toilet-humour gags: Fart, Gag, stink cloud, and the censor bleep.

Run from scripts/:  DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python3 -m pytest tests -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from chibi.audio import SOUNDS, SR, bleep_span  # noqa: E402
from chibi.backgrounds import plaza  # noqa: E402
from chibi.cast.marvel import CAPTAIN, HULK  # noqa: E402
from chibi.hai import STINK_GREEN, Fart, Gag  # noqa: E402
from chibi.kiem_tra import check_scene  # noqa: E402
from chibi.scene import Actor, Scene  # noqa: E402


def _scene() -> Scene:
    hulk = Actor("hulk", HULK, x=1.0, facing=1).do(Fart(0.5, big=True, word="BRAAAP!"))
    cap = Actor("cap", CAPTAIN, x=3.0, facing=-1).do(Fart(0.3), Gag(1.5, dur=1.0))
    return Scene(duration=3.0, background=plaza, actors=[hulk, cap])


@pytest.mark.unit
def test_fart_puts_the_cloud_behind_the_actor_and_plays_the_sound() -> None:
    scene = _scene()
    names = [(e.kind, e.name) for _, e in scene.events]
    assert ("sfx", "fart_big") in names and ("sfx", "fart") in names
    clouds = [e for _, e in scene.events if e.name == "stink"]
    hulk_cloud = min(clouds, key=lambda e: e.x)
    assert hulk_cloud.x < 1.0, "Hulk faces right, so the cloud comes out on his left"
    big = [e for _, e in scene.events if e.kind in ("shake", "flash")]
    assert len(big) == 2, "only the big one shakes and flashes"


@pytest.mark.unit
def test_cloud_and_stench_lines_show_in_the_frame() -> None:
    scene = _scene()
    assert STINK_GREEN in scene.frame_svg(1.0)
    assert "#5d8a1f" in scene.frame_svg(2.0), "Gag draws stench lines round Cap's head"
    assert check_scene(scene) == []


@pytest.mark.unit
def test_fart_returns_to_standing() -> None:
    hulk = Actor("hulk", HULK, x=1.0).do(Fart(0.0))
    st = hulk.state_at(1.5)
    assert st.x == pytest.approx(1.0) and st.rot == pytest.approx(0.0) and st.sy == pytest.approx(1.0)


@pytest.mark.unit
def test_new_sounds_are_registered_and_audible() -> None:
    for name in ("fart", "fart_big", "bleep", "ding"):
        clip = SOUNDS[name]()
        assert len(clip) > SR * 0.3 and np.abs(clip).max() > 0.1, name


@pytest.mark.unit
def test_bleep_span_covers_only_the_word() -> None:
    clip = np.full(SR, 0.2)
    out = bleep_span(clip, 0.4, 0.6)
    assert np.all(out[: int(0.4 * SR)] == 0.2) and np.all(out[int(0.6 * SR) + 1:] == 0.2)
    mid = out[int(0.45 * SR):int(0.55 * SR)]
    assert np.abs(mid).max() > 0.3 and not np.allclose(mid, 0.2)
    assert np.all(clip == 0.2), "the input clip is not changed"
    with pytest.raises(ValueError):
        bleep_span(clip, 0.6, 0.4)


# ── Toilet queue: PeeDance, Strain, censor bar, pee/drip sounds ─────────────


@pytest.mark.unit
def test_pee_dance_bounces_with_hands_low_then_stands_still() -> None:
    from chibi.hai import PeeDance
    hulk = Actor("hulk", HULK, x=1.0).do(PeeDance(0.0, dur=1.0))
    xs = {round(hulk.state_at(t).x, 3) for t in (0.0, 0.2, 0.4, 0.6)}
    assert len(xs) > 1, "shifts from foot to foot"
    assert hulk.state_at(0.3).pose.hand_front[1] > 0, "hands clutched low, in front"
    st = hulk.state_at(1.5)
    assert st.x == pytest.approx(1.0) and st.rot == pytest.approx(0.0)


@pytest.mark.unit
def test_strain_reaches_down_sweats_and_lets_go() -> None:
    from chibi.hai import Strain
    cap = Actor("cap", CAPTAIN, x=2.0, facing=-1).do(Strain(0.5, dur=1.2))
    scene = Scene(duration=2.5, background=plaza, actors=[cap])
    assert any(e.name == "sweat" for _, e in scene.events)
    assert cap.state_at(1.0).pose.hand_front[1] > 0, "hand down at the thing being lifted"
    assert "#7cc6f2" in scene.frame_svg(1.0), "sweat drops fly off the head"
    assert cap.state_at(2.0).pose.hand_front == (0.0, 0.0)


@pytest.mark.unit
def test_censor_bar_draws_over_the_bodies() -> None:
    from chibi.motion import Effect
    cap = Actor("cap", CAPTAIN, x=2.0).do(Effect(0.2, name="censor", x=2.0, y=-0.5, life=1.0,
                                                 params=(("w", 1.4),)))
    scene = Scene(duration=1.5, background=plaza, actors=[cap])
    assert "CENSORED" in scene.frame_svg(0.5)
    assert "CENSORED" not in scene.frame_svg(1.4)


@pytest.mark.unit
def test_pee_and_drip_sounds_are_registered() -> None:
    for name in ("pee", "drip"):
        clip = SOUNDS[name]()
        assert len(clip) > SR * 0.5 and np.abs(clip).max() > 0.05, name


def _centroid(clip: np.ndarray) -> float:
    sp = np.abs(np.fft.rfft(clip))
    f = np.fft.rfftfreq(len(clip), 1 / SR)
    return float((f * sp).sum() / sp.sum())


@pytest.mark.unit
@pytest.mark.parametrize("name", ["pee", "portal", "gurgle"])
def test_long_sounds_stay_soft_not_a_harsh_hiss(name: str) -> None:
    # so-loi #27: a bright white-noise hiss (centroid ~5 kHz) at voice level is painful
    clip = SOUNDS[name]()
    rms_db = 20 * np.log10(np.sqrt((clip ** 2).mean()))
    assert _centroid(clip) < 1800, name
    assert rms_db < -14, name


# ── Bellyache, toilet roll, brawl cloud, Snap word ──────────────────────────


@pytest.mark.unit
def test_bellyache_holds_the_belly_and_growls() -> None:
    from chibi.hai import Bellyache
    hulk = Actor("hulk", HULK, x=1.0, facing=1).do(Bellyache(0.5, dur=1.0, sweat=True))
    st = hulk.state_at(1.0)
    assert st.pose.show_back_hand and st.pose.hand_front[1] < 0.05
    events = hulk.events()
    assert any(e.kind == "sfx" and e.name == "gurgle" for e in events)
    assert any(e.kind == "fx" and e.name == "sweat" for e in events)
    assert not hulk.state_at(2.0).pose.show_back_hand


@pytest.mark.unit
def test_brawl_cloud_jitters_then_is_gone() -> None:
    from chibi.hai import brawl_cloud
    a, b = brawl_cloud(1.0, -1.0, 0.5, life=2.0), brawl_cloud(1.0, -1.0, 0.6, life=2.0)
    assert a and b and a != b                  # a new tangle every couple of frames
    assert brawl_cloud(1.0, -1.0, 2.1, life=2.0) == ""


@pytest.mark.unit
def test_hulk_can_hold_a_toilet_roll() -> None:
    from dataclasses import replace

    from chibi.hai import TP_WHITE, toilet_roll_prop
    hulk = Actor("hulk", replace(HULK, key="hulk_tp", prop=toilet_roll_prop), x=1.5, facing=1)
    scene = Scene(duration=1.0, background=plaza, actors=[hulk])
    assert TP_WHITE in scene.frame_svg(0.2)


@pytest.mark.unit
def test_snap_word_can_be_english() -> None:
    from chibi.cast.marvel import THANOS
    from chibi.chieu import Snap
    th = Actor("th", THANOS, x=1.0, facing=1).do(Snap(0.2, word="SNAP!"))
    words = [e.param("word") for e in th.events() if e.name == "word"]
    assert words == ["SNAP!"]


@pytest.mark.unit
@pytest.mark.parametrize("word, expected", [("WHIP!", ["WHIP!"]), ("", [])])
def test_lasso_word_can_be_english_or_none(word: str, expected: list[str]) -> None:
    from chibi.cast.dc import WONDER_WOMAN
    from chibi.chieu import LassoBind
    ww = Actor("ww", WONDER_WOMAN, x=1.0, facing=1).do(LassoBind(0.2, to_x=3.0, word=word))
    words = [e.param("word") for e in ww.events() if e.name == "word"]
    assert words == expected
