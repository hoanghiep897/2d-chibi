"""Masks, swapped heads and the wordless-film kit."""

import numpy as np
import pytest

from chibi.audio import SOUNDS
from chibi.cast.marvel import CAPTAIN, DOCTOR_DOOM, LOKI, THOR
from chibi.cast.mat_na import MASKS, mask_svg, rubber_head, swap_head, wearing
from chibi.character import Pose, draw
from chibi.khong_loi import Camera, Slide
from chibi.scene import Actor


@pytest.mark.unit
@pytest.mark.parametrize("kind", sorted(MASKS))
def test_each_mask_draws_worn_and_loose(kind: str) -> None:
    look = wearing(kind)
    assert look.head_fill == MASKS[kind].fill
    assert look.hair_front is DOCTOR_DOOM.hair_front, "Doom keeps his hood"
    assert draw(look, Pose()).main and mask_svg(kind).startswith("<g")


@pytest.mark.unit
def test_swap_head_keeps_the_body_and_takes_the_head() -> None:
    mixed = swap_head(THOR, LOKI)
    assert (mixed.body_details, mixed.cape) == (THOR.body_details, THOR.cape)
    assert (mixed.headwear, mixed.skin) == (LOKI.headwear, LOKI.skin)
    assert mixed.hand_fill == (THOR.hand_fill or THOR.skin)
    assert mixed.prop is None


@pytest.mark.unit
def test_rubber_heads_of_two_people_differ() -> None:
    assert rubber_head(THOR)("a", Pose()) != rubber_head(CAPTAIN)("a", Pose())


@pytest.mark.unit
def test_camera_cut_holds_the_old_framing_until_one_frame_before() -> None:
    cam = Camera()
    cam.cut(0.0, cam.wide(4.0, 1.0))
    cam.cut(2.0, cam.face(6.0))
    assert [round(k.t, 3) for k in cam.keys] == [0.0, 1.958, 1.958]
    assert (cam.keys[1].cx, cam.keys[2].cx) == (4.0, 6.0)


@pytest.mark.unit
def test_slide_ends_dx_away_and_upright() -> None:
    st = Actor("t", THOR, x=4.0).do(Slide(0.0, dx=-1.0, dur=0.5)).state_at(0.6)
    assert (st.x, st.rot) == (pytest.approx(3.0), 0.0)


@pytest.mark.unit
def test_cork_pops_rise_in_pitch() -> None:
    def pitch(x: np.ndarray) -> int:
        return int(np.abs(np.fft.rfft(x)).argmax())     # the click is noise, so compare peaks, not centroids
    pitches = [pitch(SOUNDS[f"cork{i}"]()) for i in range(8)]
    assert pitches == sorted(pitches) and pitches[0] < pitches[-1]
