"""Masks and swapped heads: pull one face off and find another underneath.

    wearing("goat")                  Doom's hood and body with a goat mask on
    swap_head(THOR, LOKI)            Thor's body, Loki's head
    mask_prop("doom", 0.42)          a loose mask, hand-local (Look.prop)
    rubber_head(THOR)                a whole pulled-off head, limp, hand-local
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from .. import style as S
from ..character import Drawer, Look, Pose, _head_group
from ..svg import circle, ellipse, group, n, path
from .marvel import DOCTOR_DOOM, DOOM_METAL, IRON_MAN_ARMOR, SPIDER_MAN

EYE_L = S.FACE_SHIFT - S.EYE_DX
EYE_R = S.FACE_SHIFT + S.EYE_DX


@dataclass(frozen=True)
class Mask:
    fill: str
    face: Drawer          # head-local, over the head circle


def _from_look(look: Look) -> Mask:
    def face(uid: str, p: Pose) -> str:
        return (look.face_extra(uid, p) if look.face_extra else "") + look.mask_eyes(uid, p)
    return Mask(look.head_fill or look.skin, face)


def _goat_face(uid: str, p: Pose) -> str:
    """Cheap rubber goat: sideways pupils, long pink nose, a tongue and a wisp of beard."""
    horns = "".join(path(f"M {n(x)} -0.36 Q {n(x + d * 0.02)} -0.62 {n(x + d * 0.24)} -0.64 "
                         f"Q {n(x + d * 0.12)} -0.52 {n(x + d * 0.15)} -0.34 Z", fill="#8d7a5c")
                    for x, d in ((-0.12, -1), (0.24, 1)))
    ears = "".join(path(f"M {n(x)} -0.10 Q {n(x + d * 0.22)} -0.16 {n(x + d * 0.26)} 0.06 Q {n(x + d * 0.12)} 0.08 {n(x)} 0.02 Z",
                        fill="#e6d3c0", sw=S.DETAIL_LINE) for x, d in ((-0.44, -1), (0.46, 1)))
    muzzle = ellipse(0.06, 0.22, 0.20, 0.17, "#f0c9bd", sw=S.DETAIL_LINE)
    nose = "".join(ellipse(x, 0.15, 0.022, 0.03, S.INK, stroke=None) for x in (0.0, 0.12))
    tongue = path("M 0.05 0.28 Q 0.05 0.44 0.13 0.43 Q 0.19 0.41 0.15 0.28 Z", fill="#e8667c", sw=S.DETAIL_LINE)
    eyes = "".join(ellipse(x, -0.05, 0.085, 0.075, "#f6d768", sw=S.DETAIL_LINE)
                   + ellipse(x, -0.05, 0.055, 0.018, S.INK, stroke=None) for x in (EYE_L - 0.05, EYE_R + 0.05))
    beard = path("M -0.03 0.40 L 0.02 0.60 L 0.07 0.46 L 0.12 0.58 L 0.15 0.39 Z", fill="#d8cfc0", sw=S.DETAIL_LINE)
    return ears + horns + beard + muzzle + nose + path("M -0.04 0.28 L 0.18 0.28", sw=S.DETAIL_LINE) + tongue + eyes


def _clown_face(uid: str, p: Pose) -> str:
    """The iron mask again, with a red nose and painted cheeks."""
    cheeks = "".join(circle(x, 0.14, 0.075, "#f08a9b", stroke=None) for x in (-0.24, 0.37))
    return DOCTOR_DOOM.mask_eyes(uid, p) + cheeks + circle(0.06, 0.08, 0.11, "#e2322f") + circle(0.03, 0.045, 0.026, S.WHITE, stroke=None)


MASKS: dict[str, Mask] = {
    "doom": Mask(DOOM_METAL, DOCTOR_DOOM.mask_eyes),
    "iron": _from_look(IRON_MAN_ARMOR),
    "spider": _from_look(SPIDER_MAN),
    "goat": Mask("#efe6da", _goat_face),
    "clown": Mask(DOOM_METAL, _clown_face),
}


def wearing(kind: str, base: Look = DOCTOR_DOOM) -> Look:
    """`base` with the named mask over its face (Doom keeps his hood)."""
    m = MASKS[kind]
    return replace(base, key=f"{base.key}_mask_{kind}", name=f"{base.name} (mặt nạ {kind})", head_fill=m.fill,
                   mask_eyes=m.face, face_extra=None, ear=False, alt=None)


def mask_svg(kind: str, k: float = 0.42, uid: str = "mk") -> str:
    """A loose mask centred on 0, 0."""
    m = MASKS[kind]
    return group(circle(0, 0, S.HEAD_R, m.fill) + m.face(f"{uid}{kind}", Pose()), f"scale({n(k)})")


def mask_prop(kind: str, k: float = 0.42) -> Drawer:
    return lambda uid, p: group(mask_svg(kind, k, uid), "translate(0.10 0.05) rotate(-12)")


def swap_head(body: Look, head: Look) -> Look:
    """`body` from the neck down, `head` from the neck up. The hands keep the body's colour."""
    return replace(body, key=f"{head.key}_in_{body.key}", name=f"{head.name} ({body.name})", skin=head.skin,
                   hand_fill=body.hand_fill or body.skin, hair_back=head.hair_back, face_extra=head.face_extra,
                   hair_front=head.hair_front, headwear=head.headwear, mask_eyes=head.mask_eyes,
                   head_fill=head.head_fill, ear=head.ear, prop=None, alt=None)


def rubber_head(look: Look, k: float = 0.55) -> Drawer:
    """The whole head as a limp rubber mask with eye holes, hanging from the hand (Look.prop)."""
    def draw(uid: str, p: Pose) -> str:
        head = group(_head_group(look, Pose(), f"{uid}rh{look.key}"), f"translate(0 {n(-S.HEAD_CY)})")
        holes = "".join(ellipse(x, S.EYE_Y, 0.075, 0.085, "#2a2226", sw=S.DETAIL_LINE) for x in (EYE_L, EYE_R))
        return group(head + holes, f"translate(0.06 {n(0.42 * k)}) rotate(10) scale({n(k)} {n(k * 0.86)})")
    return draw
