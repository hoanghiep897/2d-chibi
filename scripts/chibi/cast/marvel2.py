"""Marvel cast, second file: Deadpool, Groot, Ant-Man, Bruce Banner (+ Hulk with the nano gauntlet).

Same rules as marvel.py: one or two cues everyone knows, no exaggerated flaws.
"""

from __future__ import annotations

import math
from dataclasses import replace

from .. import parts
from .. import style as S
from ..character import Look, Pose
from ..svg import circle, clip, ellipse, n, path
from . import common as C
from .marvel import HULK

# Eye centres of the 3/4 face, head-local.
EYE_L = S.FACE_SHIFT - S.EYE_DX
EYE_R = S.FACE_SHIFT + S.EYE_DX

# Lens shape per expression: (rx, ry, tilt°). Masked heroes emote with the lens outline.
LENS_SHAPES = {
    "binh_thuong": (0.075, 0.05, 14),
    "gian": (0.08, 0.035, 32),
    "buon": (0.072, 0.045, -16),
    "ngac_nhien": (0.07, 0.075, 0),
    "so": (0.055, 0.075, -8),
}


def _lens_pair(p: Pose, lx: float, rx: float, y: float, k: float = 1.0) -> str:
    """Two white mask lenses whose outline carries the expression."""
    if p.expr == "vui":
        w, h = 0.08 * k, 0.09 * k
        return "".join(path(f"M {n(x - w)} {n(y + 0.03)} Q {n(x)} {n(y - h)} {n(x + w)} {n(y + 0.025)} Z",
                            fill=S.WHITE, sw=0.035) for x in (lx, rx))
    erx, ery, rot = LENS_SHAPES.get(p.expr, LENS_SHAPES["binh_thuong"])
    return C.lens(lx, y, erx * k, ery * k, rot) + C.lens(rx, y, erx * k, ery * k, -rot)


# ── Deadpool ────────────────────────────────────────────────────────────────

POOL_RED = "#b8232c"
POOL_BLACK = "#24222a"


def _pool_patches(uid: str, p: Pose) -> str:
    """The black patches around the eyes, the one cue that says Deadpool."""
    out = ""
    for x, d in ((EYE_L - 0.01, 1), (EYE_R + 0.02, -1)):
        out += ellipse(x, 0.0, 0.16, 0.135, POOL_BLACK, stroke=None,
                       extra=f'transform="rotate({n(12 * d)} {n(x)} 0)"')
    seam = path("M 0.06 -0.49 Q 0.10 -0.20 0.08 0.10", stroke=S.darker(POOL_RED, 0.35), sw=S.DETAIL_LINE)
    return parts.head_clip(uid, seam) + out


def _pool_eyes(uid: str, p: Pose) -> str:
    return _lens_pair(p, EYE_L - 0.01, EYE_R + 0.02, 0.0)


def _pool_body(uid: str, p: Pose) -> str:
    sides = (path("M -0.6 -1.3 L -0.26 -1.3 L -0.18 -0.45 L -0.6 -0.45 Z", fill=POOL_BLACK, stroke=None)
             + path("M 0.40 -1.3 L 0.6 -1.3 L 0.6 -0.45 L 0.32 -0.45 Z", fill=POOL_BLACK, stroke=None))
    strap = path("M -0.30 -1.25 L 0.42 -0.55", stroke="#5a3a2a", sw=0.06)
    belt = C.belt(-0.50, POOL_BLACK, 0.09)
    buckle = (circle(0.08, -0.455, 0.085, "#c9ccd3", sw=S.DETAIL_LINE)
              + circle(0.08, -0.455, 0.05, POOL_RED, sw=S.DETAIL_LINE * 0.7))
    pouches = "".join(path(f"M {n(x)} -0.49 l 0.11 0 l 0 0.12 l -0.11 0 Z", fill="#3a3640", sw=S.DETAIL_LINE)
                      for x in (-0.44, 0.30))
    return sides + strap + belt + pouches + buckle


def _katana_hilts(uid: str, p: Pose) -> str:
    """Two sword hilts peeking over the shoulders, behind the body."""
    out = ""
    for x0, x1 in ((-0.20, -0.62), (0.25, 0.68)):
        out += path(f"M {n(x0)} -1.05 L {n(x1)} -1.62", stroke=S.INK, sw=0.10)
        out += path(f"M {n(x0)} -1.05 L {n(x1)} -1.62", stroke="#3b3a44", sw=0.06)
        gx, gy = x0 + (x1 - x0) * 0.62, -1.05 + (-1.62 + 1.05) * 0.62
        out += ellipse(gx, gy, 0.07, 0.03, "#c9a23c", sw=S.DETAIL_LINE,
                       extra=f'transform="rotate({n(math.degrees(math.atan2(-0.57, x1 - x0)))} {n(gx)} {n(gy)})"')
    return out


def _whoopee(uid: str, p: Pose) -> str:
    """Whoopee cushion; Pose.alt = squashed flat after use."""
    if p.alt:
        return (path("M -0.17 0.02 Q 0.0 -0.06 0.17 0.02 Q 0.0 0.07 -0.17 0.02 Z", fill="#e0607a")
                + path("M 0.16 0.02 l 0.09 0.0", stroke="#e0607a", sw=0.05))
    return (ellipse(0.0, -0.04, 0.17, 0.12, "#e0607a")
            + path("M 0.15 -0.02 l 0.09 0.03", stroke="#e0607a", sw=0.06)
            + path("M -0.08 -0.09 q 0.05 -0.04 0.10 0", stroke=S.WHITE, sw=0.02))


DEADPOOL = Look(
    key="deadpool", name="Deadpool", body_fill=POOL_RED, head_fill=POOL_RED, hem="#6d151b", ear=False,
    body_details=_pool_body, face_extra=_pool_patches, mask_eyes=_pool_eyes, cape=_katana_hilts,
    hand_fill=POOL_RED,
    tags=("pha-tuong-thu-tu", "bat-tu"),
)
DEADPOOL_CUSHION = replace(DEADPOOL, key="deadpool_cushion", name="Deadpool (cầm gối xì hơi)", prop=_whoopee)

# ── Groot ───────────────────────────────────────────────────────────────────

BARK = "#8a5c3b"
BARK_DARK = S.darker(BARK, 0.35)
LEAF = "#6fb24a"


def _groot_body(uid: str, p: Pose) -> str:
    grain = "".join(path(f"M {n(x)} -1.3 C {n(x + 0.06)} -1.0 {n(x - 0.06)} -0.7 {n(x + 0.02)} 0.1",
                         stroke=BARK_DARK, sw=S.DETAIL_LINE * 0.8) for x in (-0.30, -0.05, 0.20, 0.42))
    knot = ellipse(0.12, -0.78, 0.06, 0.04, S.darker(BARK, 0.2), stroke=BARK_DARK, sw=S.DETAIL_LINE * 0.8)
    return grain + knot


def _groot_bark_face(uid: str, p: Pose) -> str:
    lines = ("M -0.36 -0.30 Q -0.20 -0.36 -0.02 -0.32 M 0.16 -0.36 Q 0.30 -0.32 0.40 -0.24 "
             "M -0.40 0.18 Q -0.30 0.30 -0.22 0.42 M 0.44 0.16 Q 0.40 0.30 0.30 0.40 "
             "M -0.10 0.34 Q 0.06 0.40 0.20 0.35")
    return parts.head_clip(uid, path(lines, stroke=BARK_DARK, sw=S.DETAIL_LINE * 0.8))


def _leaf(x: float, y: float, rot: float, k: float = 1.0) -> str:
    return path(f"M 0 0 Q {n(0.07 * k)} {n(-0.06 * k)} {n(0.16 * k)} 0 Q {n(0.07 * k)} {n(0.06 * k)} 0 0 Z",
                fill=LEAF, sw=S.DETAIL_LINE * 0.8, extra=f'transform="translate({n(x)} {n(y)}) rotate({n(rot)})"')


def _groot_sprouts(uid: str, p: Pose) -> str:
    """Twigs on the crown with a few leaves: the cue for 'tree person'."""
    twigs = path("M -0.22 -0.44 Q -0.30 -0.62 -0.24 -0.72 M 0.06 -0.50 Q 0.04 -0.70 0.12 -0.80 "
                 "M 0.30 -0.40 Q 0.42 -0.54 0.40 -0.64", stroke=BARK_DARK, sw=0.045)
    return twigs + _leaf(-0.24, -0.72, -110) + _leaf(0.12, -0.80, -60) + _leaf(0.40, -0.64, -30, 0.85)


def _potted_twig(uid: str, p: Pose) -> str:
    """Little Groot sprout in a pot (a gift)."""
    pot = path("M -0.12 -0.10 L 0.12 -0.10 L 0.09 0.08 L -0.09 0.08 Z", fill="#c86a3c", sw=S.DETAIL_LINE)
    rim = path("M -0.14 -0.14 L 0.14 -0.14 L 0.14 -0.09 L -0.14 -0.09 Z", fill="#d97c4c", sw=S.DETAIL_LINE)
    twig = path("M 0.0 -0.14 Q -0.02 -0.26 0.03 -0.36", stroke=BARK_DARK, sw=0.04)
    return pot + rim + twig + _leaf(0.03, -0.36, -60, 0.8) + _leaf(-0.01, -0.25, -150, 0.6)


GROOT = Look(
    key="groot", name="Groot", body_fill=BARK, skin="#9a6a46", hem=BARK_DARK, ear=False,
    body_details=_groot_body, face_extra=_groot_bark_face, headwear=_groot_sprouts,
    hand_fill="#9a6a46", scale=1.15, hand_scale=1.15,
    tags=("cay-coi",),
)
GROOT_POT = replace(GROOT, key="groot_pot", name="Groot (cầm chậu cây)", prop=_potted_twig)

# ── Ant-Man ─────────────────────────────────────────────────────────────────

ANT_RED = "#c22d2d"
ANT_DARK = "#2a2830"
ANT_SILVER = "#b9bdc6"


def _ant_faceplate(uid: str, p: Pose) -> str:
    """Silver mouth guard + crest stripe; lenses go on top (mask_eyes)."""
    crest = parts.head_clip(uid, path("M 0.0 -0.56 L 0.14 -0.56 L 0.12 -0.12 L 0.02 -0.12 Z",
                                      fill=ANT_SILVER, sw=S.DETAIL_LINE))
    guard = path("M -0.16 0.16 Q 0.08 0.10 0.36 0.16 L 0.32 0.40 Q 0.08 0.50 -0.12 0.40 Z",
                 fill=ANT_SILVER, sw=S.DETAIL_LINE)
    vents = path("M -0.02 0.24 L -0.02 0.38 M 0.08 0.24 L 0.08 0.40 M 0.18 0.24 L 0.18 0.38",
                 stroke=S.darker(ANT_SILVER, 0.35), sw=S.DETAIL_LINE * 0.8)
    return crest + guard + vents


def _circle_d(x: float, y: float, r: float) -> str:
    return f"M {n(x - r)} {n(y)} A {n(r)} {n(r)} 0 1 0 {n(x + r)} {n(y)} A {n(r)} {n(r)} 0 1 0 {n(x - r)} {n(y)} Z"


def _ant_eyes(uid: str, p: Pose) -> str:
    """Big round red lenses; a red lid clipped inside each lens carries the expression."""
    lid = {"gian": 0.06, "buon": -0.06, "so": -0.03}.get(p.expr, None)
    r = {"ngac_nhien": 0.15, "so": 0.15}.get(p.expr, 0.135)
    y = -0.02
    out = ""
    for i, (x, d) in enumerate(((EYE_L - 0.03, 1), (EYE_R + 0.03, -1))):
        lens = circle(x, y, r, "#7a1a22", stroke=None) + circle(x - 0.04, y - 0.05, 0.035, "#ffd6d6", stroke=None)
        if p.expr == "vui":  # cheeks push up from below
            lens += path(f"M {n(x - r)} {n(y + r * 0.45)} Q {n(x)} {n(y + r * 0.05)} {n(x + r)} {n(y + r * 0.45)} "
                         f"L {n(x + r)} {n(y + r)} L {n(x - r)} {n(y + r)} Z", fill=ANT_RED, sw=0.03)
        elif lid is not None:
            y0 = y - r * 0.5
            lens += path(f"M {n(x - r)} {n(y0 - lid * d)} L {n(x + r)} {n(y0 + lid * d)} "
                         f"L {n(x + r)} {n(y - r)} L {n(x - r)} {n(y - r)} Z", fill=ANT_RED, sw=0.03)
        out += clip(f"{uid}-antlens{i}", _circle_d(x, y, r), lens)
        out += circle(x, y, r, "none", sw=0.04)
    return out


def _ant_antennae(uid: str, p: Pose) -> str:
    return path("M -0.10 -0.46 Q -0.20 -0.70 -0.34 -0.78 M 0.22 -0.46 Q 0.26 -0.70 0.40 -0.80",
                stroke=ANT_DARK, sw=0.035)


def _ant_body(uid: str, p: Pose) -> str:
    chest = path("M -0.30 -1.3 L 0.44 -1.3 L 0.30 -0.80 L -0.18 -0.80 Z", fill=ANT_DARK, stroke=None)
    stripes = path("M -0.6 -0.78 L 0.6 -0.78 M -0.6 -0.62 L 0.6 -0.62", stroke=ANT_DARK, sw=0.05)
    belt = C.belt(-0.50, ANT_SILVER, 0.08)
    buckle = circle(0.08, -0.46, 0.08, ANT_RED, sw=S.DETAIL_LINE) + circle(0.08, -0.46, 0.035, ANT_DARK,
                                                                             stroke=None)
    return chest + stripes + belt + buckle


ANT_MAN = Look(
    key="ant_man", name="Ant-Man", body_fill=ANT_RED, head_fill=ANT_RED, hem=ANT_DARK, ear=False,
    body_details=_ant_body, face_extra=_ant_faceplate, mask_eyes=_ant_eyes, headwear=_ant_antennae,
    hand_fill=ANT_DARK,
    tags=("thu-nho",),
)

# ── Bruce Banner (Hulk's human side) and the nano gauntlet ─────────────────

BRUCE_PURPLE = "#7b5aa6"
BRUCE_HAIR = "#3b3432"
FRAME = "#2a2830"


def _bruce_hair(uid: str, p: Pose) -> str:
    """Messy dark hair; grey shows as two strands, never a filled patch (so-loi #12)."""
    curls = "".join(circle(x, y, 0.09, BRUCE_HAIR, stroke=None)
                    for x, y in ((-0.40, -0.40), (-0.18, -0.56), (0.08, -0.60), (0.32, -0.50)))
    grey = path("M -0.28 -0.50 Q -0.16 -0.56 -0.04 -0.54 M 0.14 -0.55 Q 0.26 -0.52 0.34 -0.44",
                stroke="#b9b4ae", sw=0.03)
    return C.hair_cap(BRUCE_HAIR, "side") + curls + grey


def _bruce_glasses(uid: str, p: Pose) -> str:
    """Thin rectangular frames round the eyes: outline only, so the eyes still emote."""
    out = ""
    for x in (EYE_L, EYE_R):
        out += path(f"M {n(x - 0.1)} {n(S.EYE_Y - 0.08)} h 0.2 v 0.16 h -0.2 Z", fill="none", stroke=FRAME,
                    sw=0.028)
    out += path(f"M {n(EYE_L + 0.1)} {n(S.EYE_Y - 0.03)} Q {n((EYE_L + EYE_R) / 2)} {n(S.EYE_Y - 0.07)} "
                f"{n(EYE_R - 0.1)} {n(S.EYE_Y - 0.03)}", stroke=FRAME, sw=0.025)
    out += path(f"M {n(EYE_L - 0.1)} {n(S.EYE_Y - 0.04)} L -0.45 {n(S.EYE_Y - 0.08)}", stroke=FRAME, sw=0.025)
    return out


def _bruce_body(uid: str, p: Pose) -> str:
    collar = (path("M -0.20 -1.28 L 0.06 -1.10 L -0.06 -1.02 Z", fill=S.darker(BRUCE_PURPLE, 0.15), sw=S.DETAIL_LINE)
              + path("M 0.32 -1.28 L 0.06 -1.10 L 0.18 -1.02 Z", fill=S.darker(BRUCE_PURPLE, 0.15), sw=S.DETAIL_LINE))
    buttons = "".join(circle(0.06, y, 0.02, S.WHITE, stroke=None) for y in (-0.92, -0.76, -0.60))
    placket = path("M 0.06 -1.10 L 0.06 -0.46", stroke=S.darker(BRUCE_PURPLE, 0.35), sw=S.DETAIL_LINE)
    return placket + buttons + collar + C.belt(-0.44, "#4a3a2c", 0.06)


BRUCE_BANNER = Look(
    key="bruce_banner", name="Bruce Banner", body_fill=BRUCE_PURPLE, hem="#3b3f4a",
    body_details=_bruce_body, hair_front=_bruce_hair, face_extra=_bruce_glasses,
    tags=("nha-khoa-hoc",),
)

STONES = ("#4f8cff", "#ff4f4f", "#b05cff", "#3fd06a", "#ffcf3f")


def nano_gauntlet(p: Pose, k: float = 1.0) -> str:
    """Stark's nano gauntlet over the hand disc: red knuckle band, five stones on it, the soul
    stone on the back. Pose.glow lights it and makes it crackle (the snap burns)."""
    band = path(f"M {n(-0.13 * k)} {n(-0.04 * k)} Q 0 {n(-0.13 * k)} {n(0.13 * k)} {n(-0.04 * k)}",
                stroke="#b8232c", sw=0.05 * k)
    stones = "".join(circle((-0.09 + i * 0.045) * k, (-0.055 - (2 - abs(i - 2)) * 0.012) * k, 0.022 * k, g,
                            sw=0.009) for i, g in enumerate(STONES))
    soul = circle(0, 0.04 * k, 0.034 * k, "#ff9a3f", sw=0.01)
    out = band + stones + soul
    if p.glow:
        g = p.glow
        rays = "".join(path(f"M {n(math.cos(a) * 0.16 * k)} {n(math.sin(a) * 0.16 * k)} "
                            f"l {n(math.cos(a + 0.5) * 0.08 * g * k)} {n(math.sin(a + 0.5) * 0.08 * g * k)} "
                            f"l {n(math.cos(a - 0.4) * 0.08 * g * k)} {n(math.sin(a - 0.4) * 0.08 * g * k)}",
                            stroke=STONES[i % 5], sw=0.02) for i, a in enumerate(j * math.tau / 7 + 0.3 for j in range(7)))
        out = C.glow(0, 0, 0.36 * g * k, "#ffe3a3") + out + rays
    return out


HULK_GAUNTLET = replace(HULK, key="hulk_gauntlet", name="Hulk (đeo găng vô cực)", hand_fill="#c9ccd3",
                        prop=lambda u, p: nano_gauntlet(p))

CAST: dict[str, Look] = {look.key: look for look in (DEADPOOL, GROOT, ANT_MAN, BRUCE_BANNER)}
PROP_LOOKS: dict[str, Look] = {look.key: look for look in (DEADPOOL_CUSHION, GROOT_POT, HULK_GAUNTLET)}
