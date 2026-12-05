"""HammerRecall: Mjölnir flies from wherever it is back into Thor's hand.

Run from scripts/:  DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python3 -m pytest tests -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from chibi.backgrounds import plaza  # noqa: E402
from chibi.cast.marvel import THOR  # noqa: E402
from chibi.chieu import CHIEU_THEO_NHAN_VAT, HammerRecall  # noqa: E402
from chibi.kiem_tra import check_scene  # noqa: E402
from chibi.scene import Actor, Scene  # noqa: E402


def _thor() -> Actor:
    return Actor("thor", THOR, x=3.5, facing=-1).do(HammerRecall(1.0, from_x=0.5, from_y=-0.9, flight=0.5))


@pytest.mark.unit
def test_prop_is_gone_until_the_hammer_lands_in_the_hand() -> None:
    thor = _thor()
    assert thor.state_at(0.5).pose.show_prop, "still in the hand before the call"
    assert not thor.state_at(1.2).pose.show_prop, "in flight: not in the hand yet"
    assert thor.state_at(1.6).pose.show_prop, "caught"


@pytest.mark.unit
def test_hammer_flies_from_the_start_point_to_the_hand() -> None:
    thor = _thor()
    scene = Scene(duration=2.5, background=plaza, actors=[thor])
    flying = [e for _, e in scene.events if e.name == "hammer_recall"]
    assert len(flying) == 1 and flying[0].param("fx") == 0.5 and flying[0].param("arc") == 0.4
    names = [e.name for _, e in scene.events if e.kind == "sfx"]
    assert "whoosh" in names and "clang" in names
    assert HammerRecall(1.0, flight=0.5).caught == pytest.approx(1.5)
    assert check_scene(scene) == []


@pytest.mark.unit
def test_recall_is_listed_as_a_thor_move() -> None:
    assert "HammerRecall" in CHIEU_THEO_NHAN_VAT["thor"]


@pytest.mark.unit
def test_a_higher_arc_flies_higher_mid_flight() -> None:
    def mid_y(arc: float) -> float:
        thor = Actor("thor", THOR, x=3.5, facing=-1).do(HammerRecall(0.0, from_x=0.5, from_y=-0.9, arc=arc))
        svg = Scene(duration=1.0, background=plaza, actors=[thor]).frame_svg(0.25)
        import re
        ys = [float(m) for m in re.findall(r"translate\([-\d.]+ (-[\d.]+)\) scale\([\d.]+\) rotate", svg)]
        return min(ys)
    assert mid_y(1.5) < mid_y(0.4) - 0.8
