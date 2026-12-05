"""Shapeshift: an actor wears another look for a while (Loki's disguises).

Run from scripts/:  DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python3 -m pytest tests -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from chibi.backgrounds import plaza  # noqa: E402
from chibi.cast.marvel import CAPTAIN, HULK, LOKI, loki_disguise  # noqa: E402
from chibi.kiem_tra import check_scene  # noqa: E402
from chibi.scene import Actor, Scene  # noqa: E402
from chibi.tuong_tac import Shapeshift  # noqa: E402

TINY_HULK = loki_disguise(HULK, scale=0.85)


def _loki() -> Actor:
    return Actor("loki", LOKI, x=2.0).do(Shapeshift(1.0, into=loki_disguise(CAPTAIN)),
                                         Shapeshift(3.0, into=TINY_HULK), Shapeshift(5.0, into=LOKI))


@pytest.mark.unit
def test_the_new_look_takes_over_half_way_and_stays() -> None:
    loki = _loki()
    assert loki.state_at(0.5).look is None
    assert loki.state_at(1.1).look is None, "still Loki before the half-way swap"
    assert loki.state_at(1.4).look.key == "loki_as_captain"
    assert loki.state_at(2.5).look.key == "loki_as_captain"
    tiny = loki.state_at(4.0)
    assert tiny.look.key == "loki_as_hulk" and tiny.scale == pytest.approx(0.85)
    back = loki.state_at(6.0)
    assert back.look is LOKI and back.scale == pytest.approx(1.0)


@pytest.mark.unit
def test_disguise_keeps_the_horns_and_drops_the_prop() -> None:
    cap = loki_disguise(CAPTAIN)
    assert cap.prop is None and cap.headwear is not None
    assert cap.body_fill == CAPTAIN.body_fill and cap.scale == CAPTAIN.scale


@pytest.mark.unit
def test_shapeshift_needs_a_target() -> None:
    with pytest.raises(ValueError):
        Shapeshift(1.0)


@pytest.mark.integration
def test_disguised_actor_is_drawn_in_the_new_look() -> None:
    sc = Scene(duration=6.0, background=plaza, actors=[_loki()])
    before, during, after = sc.frame_svg(0.5), sc.frame_svg(1.15), sc.frame_svg(2.5)
    assert CAPTAIN.body_fill not in before and CAPTAIN.body_fill in after
    assert "stroke-dasharray" in during, "the green shimmer shows while he changes"
    assert check_scene(sc) == []
