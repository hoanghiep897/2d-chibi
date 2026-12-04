"""Signature moves: hit timing, where actors end up, and that every effect draws.

Run from scripts/:  DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python3 -m pytest tests -q
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from chibi import chieu as C  # noqa: E402
from chibi.backgrounds import hills  # noqa: E402
from chibi.cast import CAST  # noqa: E402
from chibi.fx_registry import FX_HANDLERS  # noqa: E402
from chibi.kiem_tra import LAYER_ORDER, check_scene  # noqa: E402
from chibi.motion import Appear, Vanish  # noqa: E402
from chibi.scene import Actor, Scene  # noqa: E402

MOVES_WITH_HIT = [
    C.HammerThrow(1.0, to_x=8.0), C.ShieldThrow(1.0, to_x=8.0), C.RepulsorBlast(1.0, to_x=8.0),
    C.WebShot(1.0, to_x=8.0), C.WidowBite(1.0, to_x=8.0), C.GroundSmash(1.0), C.CloneTrick(1.0),
    C.Snap(1.0), C.MagicShield(1.0), C.PortalStep(1.0, to_x=8.0),
]


def _scene(*actors: Actor, duration: float = 4.0) -> Scene:
    return Scene(duration=duration, background=hills, actors=list(actors))


def _showcase() -> Scene:
    spec = importlib.util.spec_from_file_location("s", ROOT / "scenes" / "trinh_dien_chieu.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build()


@pytest.mark.unit
@pytest.mark.parametrize("move", MOVES_WITH_HIT, ids=lambda m: type(m).__name__)
def test_hit_falls_inside_the_move(move) -> None:  # noqa: ANN001
    assert move.start <= move.hit <= move.end


@pytest.mark.unit
@pytest.mark.parametrize("move", [C.HammerThrow(0.5, to_x=8.0), C.ShieldThrow(0.5, to_x=8.0)],
                         ids=lambda m: type(m).__name__)
def test_thrown_weapon_sounds_on_the_hit_and_caster_stays_put(move) -> None:  # noqa: ANN001
    a = Actor("x", CAST["thor"], x=3.0).do(move)
    sounds = [e for e in a.events() if e.kind == "sfx" and abs(e.t - move.hit) < 1e-6]
    assert sounds, "impact sound must land on .hit"
    assert a.state_at(move.end + 0.1).x == pytest.approx(3.0)


@pytest.mark.unit
def test_portal_step_ends_at_target_and_counts_as_teleport() -> None:
    move = C.PortalStep(0.5, to_x=7.0)
    a = Actor("doctor_strange", CAST["doctor_strange"], x=2.0).do(move)
    end = a.state_at(move.end + 0.1)
    assert end.x == pytest.approx(7.0) and end.alpha == pytest.approx(1.0)
    assert check_scene(_scene(a)) == []


@pytest.mark.unit
def test_dissolve_fades_then_leaves_actor_invisible() -> None:
    move = C.Dissolve(1.0)
    a = Actor("loki", CAST["loki"], x=8.0).do(move)
    assert 0.0 < a.state_at(1.0 + move.dur / 2).alpha < 1.0
    assert a.state_at(move.end + 0.1).visible is False


@pytest.mark.unit
def test_appear_and_vanish_toggle_visibility_without_moving() -> None:
    a = Actor("thor", CAST["thor"], x=3.0, visible=False).do(Appear(1.0), Vanish(2.0))
    assert a.state_at(0.5).visible is False
    assert a.state_at(1.5).visible is True and a.state_at(1.5).x == 3.0
    assert a.state_at(2.5).visible is False


@pytest.mark.unit
def test_every_registered_effect_uses_a_known_layer() -> None:
    assert FX_HANDLERS, "chieu.py should register its effects on import"
    for name, (layer, _) in FX_HANDLERS.items():
        assert layer in LAYER_ORDER, f"{name} -> {layer}"


@pytest.mark.unit
def test_every_character_has_a_signature_move() -> None:
    assert set(C.CHIEU_THEO_NHAN_VAT) == set(CAST)


@pytest.mark.integration
def test_showcase_passes_checks_and_draws_every_registered_effect() -> None:
    scene = _showcase()
    assert check_scene(scene) == []
    used = {e.name for _, e in scene.events if e.kind == "fx" and e.name in FX_HANDLERS}
    assert used == set(FX_HANDLERS), f"effects not shown in the reel: {set(FX_HANDLERS) - used}"
    for actor, e in scene.events:
        if e.kind == "fx" and e.name in FX_HANDLERS:
            layer, draw = FX_HANDLERS[e.name]
            assert draw(scene, actor, e, e.t + e.dur * 0.4).strip(), e.name
