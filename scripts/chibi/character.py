"""Character = Look (what it wears) + Pose (what it is doing this frame).

draw() returns three layers so a scene can slot effects between them:
    back  : cape, back hand
    main  : body, head, face, hair, headwear
    front : front hand, then the prop ABOVE the hand (so-loi.md #2)
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Callable

from . import parts
from . import style as S
from .svg import group, n

PORTRAIT_D = 3.7      # canvas height in D units (room for horns and 1.25x giants)
PORTRAIT_BASE = 0.90  # feet line, as a fraction of the canvas height

Drawer = Callable[[str, "Pose"], str]


@dataclass(frozen=True)
class Look:
    key: str
    name: str
    body_fill: str
    skin: str = S.SKIN
    hand_fill: str | None = None          # gloves; defaults to skin
    hem: str | None = None
    body_details: Drawer | None = None    # clipped inside the body tube
    hair_back: Drawer | None = None       # head-local, behind the head circle
    face_extra: Drawer | None = None      # head-local, beard / goatee / mask lines
    hair_front: Drawer | None = None      # head-local, over the face
    headwear: Drawer | None = None        # head-local, on top of everything on the head
    cape: Drawer | None = None            # actor-local, behind the body
    prop: Drawer | None = None            # hand-local, drawn above the front hand
    mask_eyes: Drawer | None = None       # head-local, replaces bean eyes (masked heroes)
    head_fill: str | None = None          # helmet / mask colour instead of skin
    hand_scale: float = 1.0               # giants get bigger hands
    ear: bool = True
    scale: float = 1.0
    humanoid: bool = True
    tags: tuple[str, ...] = field(default_factory=tuple)
    alt: "Look | None" = None             # second costume, worn while Pose.alt (unmasked, phone dead...)


@dataclass(frozen=True)
class Pose:
    expr: str = "binh_thuong"
    head_rot: float = 0.0                 # degrees, around the neck (nod / shake)
    head_dx: float = 0.0
    head_dy: float = 0.0
    hand_front: tuple[float, float] = (0.0, 0.0)   # offset from the default spot
    hand_back: tuple[float, float] = (0.0, 0.0)
    show_back_hand: bool = False
    show_front_hand: bool = True
    prop_rot: float = 0.0
    show_prop: bool = True
    glow: float = 0.0                     # 0..1, for props that light up
    mouth: str = ""                       # override the expression's mouth ("talk" while speaking)
    alt: bool = False                     # wear Look.alt / props switch to their second state

    def with_(self, **kw: object) -> "Pose":
        return replace(self, **kw)


@dataclass(frozen=True)
class Layers:
    back: str
    main: str
    front: str

    def all(self) -> str:
        return self.back + self.main + self.front


def _head_group(look: Look, pose: Pose, uid: str) -> str:
    skin = look.head_fill or look.skin
    inner = ""
    if look.hair_back:
        inner += look.hair_back(uid, pose)
    if look.ear:
        inner += parts.ear(look.skin)
    inner += parts.head(skin, cy=0.0)
    extra = look.face_extra(uid, pose) if look.face_extra else ""
    if look.mask_eyes:  # mask pattern goes under the lenses
        inner += extra + parts.face(pose.expr, eyes="none") + look.mask_eyes(uid, pose)
    else:
        inner += parts.face(pose.expr, mouth=pose.mouth) + extra
    if look.hair_front:
        inner += look.hair_front(uid, pose)
    if look.headwear:
        inner += look.headwear(uid, pose)
    inner += parts.expression_marks(pose.expr)
    t = (f"translate({n(pose.head_dx)} {n(S.HEAD_CY + pose.head_dy)}) "
         f"rotate({n(pose.head_rot)} 0 0.45)")
    return group(inner, t)


def draw(look: Look, pose: Pose | None = None, uid: str = "a") -> Layers:
    """Draw one character in actor-local D units (origin = bottom centre)."""
    pose = pose or Pose()
    if pose.alt and look.alt:
        look = look.alt
    hand_fill = look.hand_fill or look.skin

    back = look.cape(uid, pose) if look.cape else ""
    if pose.show_back_hand:
        bx, by = S.HAND_BACK[0] + pose.hand_back[0], S.HAND_BACK[1] + pose.hand_back[1]
        back += parts.hand(bx, by, hand_fill, S.HAND_R * look.hand_scale)

    details = look.body_details(uid, pose) if look.body_details else ""
    main = parts.body(uid, look.body_fill, details, hem=look.hem) + _head_group(look, pose, uid)

    front = ""
    fx, fy = S.HAND_FRONT[0] + pose.hand_front[0], S.HAND_FRONT[1] + pose.hand_front[1]
    if pose.show_front_hand:
        front += parts.hand(fx, fy, hand_fill, S.HAND_R * look.hand_scale)
        if look.prop and pose.show_prop:
            front += group(look.prop(uid, pose), f"translate({n(fx)} {n(fy)}) rotate({n(pose.prop_rot)})")
    return Layers(back=back, main=main, front=front)


def portrait_svg(look: Look, pose: Pose | None = None, size: int = 512, uid: str = "p",
                 bg: str | None = None) -> str:
    """A single character on its own canvas (used by the exporter)."""
    d = size / PORTRAIT_D
    layers = draw(look, pose, uid)
    bg_rect = f'<rect width="{size}" height="{size}" fill="{bg}"/>' if bg else ""
    t = f"translate({n(size * 0.47)} {n(size * PORTRAIT_BASE)}) scale({n(d * look.scale)})"
    body = group(parts.shadow() + layers.all(), t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 {size} {size}">{bg_rect}{body}</svg>')
