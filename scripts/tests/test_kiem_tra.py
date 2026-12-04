"""The self-checks must catch the bugs logged in references/so-loi.md.

Run from scripts/:  DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python3 -m pytest tests -q
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from chibi import style as S  # noqa: E402
from chibi.backgrounds import hills  # noqa: E402
from chibi.cast import CAST  # noqa: E402
from chibi.kiem_tra import check_looks, check_scene  # noqa: E402
from chibi.motion import Action, Dash, JumpFlip, PoofIn, PoofOut, State, Walk  # noqa: E402
from chibi.scene import Actor, Scene  # noqa: E402
from chibi.svg import path, text  # noqa: E402


@dataclass(frozen=True)
class SnapToStart(Action):
    """Buggy action: places the actor at an absolute x, ignoring where it was."""
    x: float = 3.0
    dur: float = 0.5

    def during(self, st: State, lt: float) -> State:
        return st.with_(x=self.x)


def _scene(*actors: Actor) -> Scene:
    return Scene(duration=4.0, background=hills, actors=list(actors))


@pytest.mark.unit
def test_check_scene_flags_actor_snapping_back_between_beats() -> None:
    a = Actor("thor", CAST["thor"], x=3.0).do(Dash(0.5, dx=3.0), SnapToStart(1.5, x=3.0))
    problems = check_scene(_scene(a))
    assert any("thor" in p and "1.50s" in p for p in problems)


@pytest.mark.unit
def test_check_scene_passes_when_moves_chain() -> None:
    a = Actor("thor", CAST["thor"], x=2.0).do(Walk(0.2, dur=1.0, dx=1.5), Dash(1.5, dx=2.0),
                                            JumpFlip(2.2, dx=-2.0))
    assert check_scene(_scene(a)) == []


@pytest.mark.unit
def test_teleport_may_jump() -> None:
    a = Actor("loki", CAST["loki"], x=2.0).do(PoofOut(0.5), PoofIn(1.0, x=9.0))
    assert check_scene(_scene(a)) == []
    assert a.state_at(2.0).x == 9.0


@pytest.mark.unit
def test_jump_last_held_drawing_is_on_the_ground() -> None:
    jump = JumpFlip(1.0, dx=2.0, dur=0.9, height=2.0)
    a = Actor("hulk", CAST["hulk"], x=1.0).do(jump)
    last_frame = a.state_at(jump.end - 1 / S.FPS)
    assert abs(last_frame.y) < 1e-6
    assert abs(last_frame.x - 3.0) < 1e-6


@pytest.mark.unit
def test_whole_cast_passes_character_checks() -> None:
    assert check_looks(list(CAST.values())) == []


@pytest.mark.unit
def test_fringe_over_eyes_is_flagged() -> None:
    low_fringe = lambda u, p: path("M -0.55 -0.6 L 0.6 -0.6 L 0.6 0.12 L -0.55 0.12 Z", fill="#333")  # noqa: E731
    bad = replace(CAST["black_widow"], key="bad", hair_front=low_fringe)
    assert any("che mắt" in p for p in check_looks([bad]))


@pytest.mark.unit
def test_text_escapes_and_keeps_vietnamese() -> None:
    out = text(0, 0, "RẦM! <b>", 1.0, "#fff", sw=0.1)
    assert "RẦM! &lt;b&gt;" in out
    assert out.count("<text") == 2  # stroke copy under the fill copy


@pytest.mark.integration
def test_sample_scene_passes_checks() -> None:
    spec = importlib.util.spec_from_file_location("s", ROOT / "scenes" / "mau_thor_loki.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    scene = mod.build()
    assert check_scene(scene) == []
    svg = scene.frame_svg(7.3)  # hammer lands at 6.95 + 0.55 * 0.5 = 7.225 s
    assert svg.startswith("<svg") and "RẦM!" in svg
