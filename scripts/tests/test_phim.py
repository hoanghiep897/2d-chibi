"""Short-film features: costume swap, lip flap, captions, voices, decor, entrances.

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
from chibi import style as S  # noqa: E402
from chibi.backgrounds import plaza  # noqa: E402
from chibi.cast import CAST  # noqa: E402
from chibi.cast.marvel import DOCTOR_DOOM, DOOM_UNMASKED  # noqa: E402
from chibi.character import Pose, draw  # noqa: E402
from chibi.kiem_tra import check_looks, check_scene  # noqa: E402
from chibi.loi_thoai import add_line  # noqa: E402
from chibi.motion import DropIn, LiftOff, Reach, Talk, Unmask  # noqa: E402
from chibi.parts import face  # noqa: E402
from chibi.scene import Actor, Decor, Scene  # noqa: E402


def _tone_clip(tmp_path: Path, pattern: list[float]) -> str:
    """0.5 s blocks of loud tone (1) or silence (0)."""
    sr = audio.SR
    t = np.arange(int(0.5 * sr)) / sr
    x = np.concatenate([np.sin(2 * np.pi * 220 * t) * 0.5 * a for a in pattern])
    p = tmp_path / "line.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    return str(p)


@pytest.mark.unit
def test_alt_costume_is_drawn_while_pose_alt() -> None:
    masked = draw(DOCTOR_DOOM, Pose()).main
    unmasked = draw(DOCTOR_DOOM, Pose(alt=True)).main
    assert masked != unmasked
    assert unmasked == draw(DOOM_UNMASKED, Pose(alt=True)).main


@pytest.mark.unit
def test_alt_costumes_pass_character_checks() -> None:
    assert check_looks([DOCTOR_DOOM]) == []  # also checks DOOM_UNMASKED via Look.alt


@pytest.mark.unit
def test_unmask_switches_costume_halfway_and_keeps_it() -> None:
    move = Unmask(1.0)
    a = Actor("doom", DOCTOR_DOOM, x=2.0).do(move)
    assert a.state_at(1.1).pose.alt is False
    assert a.state_at(1.0 + move.dur * 0.6).pose.alt is True
    assert a.state_at(move.end + 0.5).pose.alt is True


@pytest.mark.unit
def test_mouth_override_replaces_expression_mouth() -> None:
    assert face("binh_thuong", mouth="talk") != face("binh_thuong")
    assert face("so", eyes="none", mouth="talk") == face("so", eyes="none")  # masks hide it


@pytest.mark.unit
def test_talk_opens_mouth_only_where_the_clip_is_loud(tmp_path: Path) -> None:
    clip = _tone_clip(tmp_path, [1, 0, 1])
    talk = Talk(2.0, clip=clip)
    assert talk.dur == pytest.approx(1.5, abs=0.01)
    a = Actor("kid", CAST["cau_be"], x=2.0).do(talk)
    assert a.state_at(2.2).pose.mouth == "talk"
    assert a.state_at(2.75).pose.mouth == "closed"
    assert a.state_at(3.2).pose.mouth == "talk"


@pytest.mark.unit
def test_add_line_puts_voice_caption_and_lip_flap(tmp_path: Path) -> None:
    clip = _tone_clip(tmp_path, [1, 1])
    voices, caps = [], []
    kid = Actor("kid", CAST["cau_be"], x=2.0)
    end = add_line(kid, 1.0, clip, "Mom!", voices, caps)
    assert end == pytest.approx(2.0, abs=0.01)
    assert voices[0].t == 1.0 and caps[0].words == "Mom!" and caps[0].dur > 1.0
    assert any(isinstance(x, Talk) for x in kid.actions)


@pytest.mark.unit
def test_add_line_refuses_a_silent_clip(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="silent"):
        add_line(None, 0.0, _tone_clip(tmp_path, [0, 0]), "...", [], [])


@pytest.mark.unit
def test_mix_ducks_music_under_voice(tmp_path: Path) -> None:
    clip = _tone_clip(tmp_path, [1, 1])
    out = audio.mix([], 6.0, tmp_path / "mix.wav", voices=[(3.0, clip, 1.0)], music=0.4)
    with wave.open(str(out)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2)[:, 0] / 32768
    sr = audio.SR
    assert np.abs(x[int(1.0 * sr):int(2.5 * sr)]).max() > 0.02, "music bed is playing"
    assert np.abs(x[int(3.1 * sr):int(3.9 * sr)]).max() > 0.3, "the voice is on top"


@pytest.mark.unit
def test_drop_in_and_lift_off_are_teleports_that_pass_checks() -> None:
    a = Actor("thor", CAST["thor"], x=3.0, visible=False).do(DropIn(0.5), LiftOff(2.0))
    assert a.state_at(0.6).y < -1.0
    assert a.state_at(1.4).y == 0.0 and a.state_at(1.4).visible
    assert a.state_at(3.0).visible is False
    assert check_scene(Scene(duration=3.5, background=plaza, actors=[a])) == []


@pytest.mark.unit
def test_reach_eases_out_and_back() -> None:
    a = Actor("doom", DOCTOR_DOOM, x=2.0).do(Reach(1.0, dur=1.0, to=(0.4, -0.2)))
    assert a.state_at(1.5).pose.hand_front == pytest.approx((0.4, -0.2))
    assert a.state_at(2.1).pose.hand_front == (0.0, 0.0)


@pytest.mark.integration
def test_vertical_frame_has_caption_and_decor(tmp_path: Path) -> None:
    clip = _tone_clip(tmp_path, [1, 1])
    voices, caps = [], []
    kid = Actor("kid", CAST["cau_be"], x=2.0)
    add_line(kid, 0.5, clip, "Mom! It's <Iron Man>!", voices, caps)
    sign = Decor(0.0, 2.0, lambda sc, t: '<rect id="sign" width="1" height="1"/>', layer="fx_under")
    scene = Scene(duration=3.0, background=plaza, actors=[kid], captions=caps, voices=voices, decor=[sign],
                  width=1080, height=1920, d_px=240, ground_at=0.68)
    svg = scene.frame_svg(1.0)
    assert 'width="1080" height="1920"' in svg
    assert "It&#x27;s" in svg or "It's" in svg
    assert "&lt;Iron Man&gt;" in svg and 'id="sign"' in svg
    assert 'id="sign"' not in scene.frame_svg(2.5)
    assert S.FPS == scene.fps


@pytest.mark.unit
def test_trim_overlaps_ends_each_subtitle_when_the_next_starts() -> None:
    from chibi.loi_thoai import trim_overlaps
    from chibi.scene import Caption
    caps = [Caption(1.0, 1.5, "b"), Caption(0.0, 1.35, "a"), Caption(3.0, 1.0, "c")]
    out = trim_overlaps(caps)
    assert [c.words for c in out] == ["a", "b", "c"]
    assert out[0].dur == pytest.approx(1.0) and out[1].dur == pytest.approx(1.5) and out[2].dur == 1.0
    assert caps[1].dur == 1.35, "input not changed"
    assert trim_overlaps([]) == []
