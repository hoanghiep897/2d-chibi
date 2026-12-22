"""Shang-Chi's rings, Gambit's cards and staff, and the small actions they needed."""

import pytest

from chibi.audio import SOUNDS, TING_SCALE
from chibi.cast import CAST
from chibi.cast.marvel3 import RING_COUNT, STAFF_UP, gambit_with_rings, ring_slot
from chibi.character import Pose, draw
from chibi.chieu import CardThrow, Flurry, RingBarrage, RingOrbit, StaffSpin
from chibi.kiem_tra import check_scene
from chibi.motion import Expr, Place, Run, Wear
from chibi.scene import Actor, Scene


@pytest.mark.unit
@pytest.mark.parametrize("move, count", [(Flurry(1.0, count=8), 8), (RingBarrage(1.0), RING_COUNT),
                                         (CardThrow(1.0, count=3), 3)], ids=["flurry", "rings", "cards"])
def test_every_landing_is_inside_the_move_and_in_order(move, count) -> None:  # noqa: ANN001
    assert len(move.hits) == count
    assert list(move.hits) == sorted(move.hits)
    assert move.start < move.hits[0] and move.hits[-1] <= move.end + 1e-9


@pytest.mark.unit
def test_quiet_barrage_has_no_impacts() -> None:
    st = Actor("s", CAST["shang_chi"], x=0.0).initial()
    assert any(e.name == "star" for e in RingBarrage(0.0).events(st))
    assert not any(e.name == "star" for e in RingBarrage(0.0, quiet=True).events(st))


@pytest.mark.unit
def test_dud_cards_do_not_explode() -> None:
    st = Actor("g", CAST["gambit"], x=0.0).initial()
    booms = [e for e in CardThrow(0.0, count=3, duds=1).events(st) if e.name == "card_boom"]
    assert len(booms) == 2


@pytest.mark.unit
def test_all_ten_rings_fit_on_the_staff() -> None:
    assert ring_slot(RING_COUNT - 1) < STAFF_UP - 0.14


@pytest.mark.unit
def test_staff_draws_one_more_ring_per_count_and_rejects_eleven() -> None:
    sizes = [len(draw(gambit_with_rings(i), Pose()).front) for i in range(RING_COUNT + 1)]
    assert sizes == sorted(set(sizes))
    with pytest.raises(ValueError):
        gambit_with_rings(RING_COUNT + 1)


@pytest.mark.unit
def test_wear_keeps_the_new_look_and_place_moves_without_smoke() -> None:
    look = gambit_with_rings(3)
    a = Actor("g", CAST["gambit"], x=2.0).do(Wear(1.0, look=look), Place(2.0, x=7.0, facing=-1))
    assert a.state_at(0.5).look is None
    assert a.state_at(1.5).look is look
    assert (a.state_at(2.1).x, a.state_at(2.1).facing) == (7.0, -1)
    assert not any(e.name == "smoke" for e in a.events())


@pytest.mark.unit
def test_run_ends_on_the_ground_at_dx() -> None:
    st = Actor("g", CAST["gambit"], x=1.0).do(Run(0.0, dx=5.0, dur=1.0, rattle="jingle")).state_at(1.0)
    assert (st.x, st.y) == (pytest.approx(6.0), 0.0)


@pytest.mark.unit
def test_ting_notes_rise_and_are_registered() -> None:
    assert list(TING_SCALE) == sorted(TING_SCALE)
    assert {f"ting{i}" for i in range(RING_COUNT)} <= set(SOUNDS)
    assert all(0.1 < abs(SOUNDS[k]()).max() <= 1.6 for k in ("ting0", "ting9", "jingle", "kaching"))


@pytest.mark.unit
def test_orbit_and_spin_hide_or_blur_the_prop() -> None:
    st = Actor("s", CAST["shang_chi"], x=0.0).initial()
    assert RingOrbit(0.0).during(st, 0.5).pose.show_prop is False
    assert StaffSpin(0.0, dur=1.0).during(st, 0.5).pose.glow > 0.9


@pytest.mark.unit
def test_face_change_in_mid_run_is_not_a_position_jump() -> None:
    runner = Actor("g", CAST["gambit"], x=1.0).do(Run(0.0, dx=12.0, dur=1.0), Expr(0.5, expr="vui"))
    assert check_scene(Scene(duration=2.0, background=lambda sc: "", actors=[runner])) == []
