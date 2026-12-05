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
