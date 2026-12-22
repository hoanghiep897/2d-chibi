"""Marvel cast, third file: Shang-Chi (ten rings) and Gambit (bo staff, coat).

Same rules as marvel.py: one or two cues everyone knows, no exaggerated flaws.
"""

from __future__ import annotations

from dataclasses import replace
from functools import lru_cache

from .. import parts
from .. import style as S
from ..character import Look, Pose
from ..svg import circle, ellipse, n, path, poly, star_points
from . import common as C

EYE_L = S.FACE_SHIFT - S.EYE_DX
EYE_R = S.FACE_SHIFT + S.EYE_DX

RING_GOLD = "#f2b632"
RING_GLOW = "#ffb23e"
RING_COUNT = 10

# ── The ten rings ───────────────────────────────────────────────────────────


def ring_svg(x: float, y: float, rx: float, ry: float, glow: float = 0.0) -> str:
    """One ring: gold band with an ink edge on both sides. rx = ry: seen from the front;
    a small rx or ry: seen edge-on (round an arm, on a pole)."""
    halo = ellipse(x, y, rx + 0.03, ry + 0.03, "none", stroke=RING_GLOW, sw=0.13,
                   extra=f'opacity="{n(0.45 * glow)}"') if glow else ""
    return (halo + ellipse(x, y, rx, ry, "none", sw=0.075) + ellipse(x, y, rx, ry, "none", stroke=RING_GOLD, sw=0.042))


# ── Shang-Chi ───────────────────────────────────────────────────────────────

SHANG_RED = "#b3282d"
SHANG_DARK = "#26232b"
HAIR_BLACK = "#201d24"


def _shang_body(uid: str, p: Pose) -> str:
    """Red jacket, black diagonal flap, a few dragon scales on the chest, black sash."""
    line = S.darker(SHANG_RED, 0.35)
    scales = "".join(path(f"M {n(x)} {n(y)} q 0.05 0.07 0.1 0", stroke=line, sw=S.DETAIL_LINE * 0.8)
                     for y, xs in ((-0.96, (-0.30, -0.18, -0.06)), (-0.86, (-0.24, -0.12, 0.0)),
                                   (-0.76, (-0.30, -0.18, -0.06, 0.06))) for x in xs)
    flap = path("M 0.36 -1.3 L 0.06 -0.46", stroke=S.INK, sw=0.10) + path("M 0.36 -1.3 L 0.06 -0.46",
                                                                       stroke=SHANG_DARK, sw=0.055)
    collar = path("M -0.26 -1.26 L 0.06 -1.02 L 0.36 -1.26 L 0.36 -1.14 L 0.06 -0.92 L -0.26 -1.14 Z",
                  fill=SHANG_DARK, sw=S.DETAIL_LINE)
    trousers = path("M -0.6 -0.34 L 0.6 -0.34 L 0.6 0.1 L -0.6 0.1 Z", fill=SHANG_DARK, sw=S.DETAIL_LINE)
    return scales + flap + collar + trousers + C.belt(-0.46, SHANG_DARK, 0.12)


def _shang_hair(uid: str, p: Pose) -> str:
    """Short black hair swept up off the forehead."""
    quiff = path("M -0.10 -0.36 Q -0.06 -0.66 0.22 -0.68 Q 0.44 -0.66 0.50 -0.40 Q 0.30 -0.46 0.16 -0.36 Z",
                 fill=HAIR_BLACK)
    return C.hair_cap(HAIR_BLACK, "slick") + quiff


def _ringed_arm(uid: str, p: Pose) -> str:
    """Five rings stacked behind the floating hand, as if round a forearm."""
    return "".join(ring_svg(-0.15 - i * 0.075, 0.0, 0.035, 0.115, p.glow) for i in range(4, -1, -1))


SHANG_CHI = Look(
    key="shang_chi", name="Shang-Chi", body_fill=SHANG_RED, skin="#f3d2bb", hem="#16141a",
    body_details=_shang_body, hair_front=_shang_hair, prop=_ringed_arm,
    tags=("vo-thuat", "muoi-vong"),
)
SHANG_CHI_BARE = replace(SHANG_CHI, key="shang_chi_bare", name="Shang-Chi (mất vòng)", prop=None)

# ── Gambit ──────────────────────────────────────────────────────────────────

COAT = "#8a5a36"
COWL = "#25222b"
KINETIC = "#ff4fb0"
GAMBIT_HAIR = "#7a4a2b"


def _gambit_body(uid: str, p: Pose) -> str:
    """Magenta chest plate between the two open sides of a long brown coat."""
    plate = path("M -0.26 -1.3 L 0.40 -1.3 L 0.30 -0.78 L 0.06 -0.66 L -0.18 -0.78 Z", fill="#c0397f",
                 sw=S.DETAIL_LINE)
    rib = path("M 0.06 -1.2 L 0.06 -0.68 M -0.20 -0.96 L 0.33 -0.96", stroke=S.darker("#c0397f", 0.35),
               sw=S.DETAIL_LINE)
    left = path("M -0.6 -1.3 L -0.24 -1.3 L -0.16 0.1 L -0.6 0.1 Z", fill=COAT, sw=S.DETAIL_LINE)
    right = path("M 0.38 -1.3 L 0.6 -1.3 L 0.6 0.1 L 0.30 0.1 Z", fill=COAT, sw=S.DETAIL_LINE)
    return plate + rib + C.belt(-0.48, "#c9ccd3", 0.06) + left + right


def _gambit_cape(uid: str, p: Pose) -> str:
    tails = C.cape(COAT, 0.06)
    collar = path("M -0.46 -1.02 L -0.60 -1.46 L -0.20 -1.22 Z M 0.44 -1.02 L 0.60 -1.42 L 0.24 -1.22 Z", fill=COAT)
    return tails + collar


def _gambit_cowl(uid: str, p: Pose) -> str:
    """Black cowl round the face (open over hair and chin), messy brown hair on top."""
    band = path("M -0.52 0.0 A 0.52 0.52 0 1 1 0.52 0.0 A 0.52 0.52 0 1 1 -0.52 0.0 Z "
                "M -0.33 0.02 Q -0.33 -0.26 -0.20 -0.28 L 0.32 -0.28 Q 0.44 -0.24 0.44 0.02 Q 0.42 0.42 0.06 0.44 "
                "Q -0.30 0.42 -0.33 0.02 Z", fill=COWL, sw=S.DETAIL_LINE, extra='fill-rule="evenodd"')
    hair = path(poly([(-0.50, -0.20), (-0.56, -0.42), (-0.42, -0.40), (-0.40, -0.62), (-0.22, -0.54), (-0.10, -0.74),
                      (0.06, -0.58), (0.24, -0.72), (0.30, -0.54), (0.48, -0.56), (0.44, -0.40), (0.54, -0.30),
                      (0.36, -0.27), (0.22, -0.31), (0.10, -0.25), (-0.06, -0.33), (-0.20, -0.26), (-0.34, -0.33)]),
                fill=GAMBIT_HAIR)
    return band + hair


def _gambit_eyes(uid: str, p: Pose) -> str:
    """Red glints on black eyes, plus stubble. Drawn over the shared face."""
    r = 0.0 if p.expr == "vui" else 0.022 if p.expr in ("ngac_nhien", "so") else 0.024
    eyes = "".join(circle(x, S.EYE_Y + 0.005, r, "#ff2f3c", stroke=None) for x in (EYE_L, EYE_R)) if r else ""
    stubble = "".join(path(f"M {n(x)} {n(y)} l 0 0.03", stroke="#a5786a", sw=0.014)
                      for x, y in ((-0.10, 0.27), (-0.03, 0.33), (0.05, 0.35), (0.13, 0.33), (0.20, 0.27)))
    return stubble + eyes


def _sparkle_eyes(uid: str, p: Pose) -> str:
    """Star-struck: gold star eyes, blush, open grin (Pose.alt)."""
    out = "".join(ellipse(x, 0.15, 0.08, 0.04, S.BLUSH, stroke=None, extra='opacity="0.9"')
                  for x in (EYE_L - 0.07, EYE_R + 0.07))
    out += "".join(path(poly(star_points(x, S.EYE_Y - 0.01, 0.125, 0.055, 5)), fill="#ffd43b", sw=0.024)
                   + circle(x - 0.02, S.EYE_Y - 0.03, 0.018, S.WHITE, stroke=None) for x in (EYE_L, EYE_R))
    return out + parts.mouth(p.mouth if p.mouth not in ("", "closed") else "talk_wide")


STAFF_UP = 1.30          # hand to the top tip
STAFF_DOWN = 0.62        # hand to the bottom tip (stops at the floor when he stands)
RING_FIRST = 0.20        # first ring sits this far from the hand
RING_STEP = 0.085


def ring_slot(i: int) -> float:
    """Distance from the hand of ring i on the staff (0 = nearest the hand)."""
    return RING_FIRST + i * RING_STEP


def _staff(rings: int):  # noqa: ANN202
    def draw(uid: str, p: Pose) -> str:
        up, down = STAFF_UP, STAFF_DOWN
        blur = (circle(0, 0, up, KINETIC, stroke=None, extra=f'opacity="{n(0.20 * p.glow)}"')
                + circle(0, 0, up * 0.92, "none", stroke=KINETIC, sw=0.06, extra=f'opacity="{n(0.6 * p.glow)}"')
                if p.glow else "")
        shaft = f"M 0 {n(-up)} L 0 {n(down)}"
        pole = path(shaft, sw=0.105) + path(shaft, stroke="#b9bdc6", sw=0.055)
        pole += "".join(path(f"M 0 {n(y)} L 0 {n(y + d)}", stroke=c, sw=w)
                        for y, d in ((-up, 0.14), (down, -0.14)) for c, w in ((S.INK, 0.13), (KINETIC, 0.075)))
        worn = "".join(ring_svg(0.0, -ring_slot(i), 0.125, 0.035) for i in range(rings))
        # the hand grips over the pole, so repeat a small fist on top of it
        fist = circle(0, 0, 0.075, COWL, sw=0.03)
        return blur + pole + worn + fist
    return draw


GAMBIT = Look(
    key="gambit", name="Gambit", body_fill="#2f2b36", hem="#17151b",
    body_details=_gambit_body, cape=_gambit_cape, face_extra=_gambit_eyes, hair_front=_gambit_cowl,
    hand_fill=COWL, prop=_staff(0), ear=False,
    tags=("dot-bien", "gay"),
)


@lru_cache(maxsize=None)
def gambit_with_rings(count: int) -> Look:
    """Gambit with `count` of the ten rings on his staff. Pose.alt = star-struck eyes."""
    if not 0 <= count <= RING_COUNT:
        raise ValueError(f"count must be 0..{RING_COUNT}, got {count}")
    base = replace(GAMBIT, key=f"gambit_{count}", name=f"Gambit ({count} vòng trên gậy)", prop=_staff(count))
    dazzled = replace(base, key=f"gambit_{count}_star", face_extra=None, mask_eyes=_sparkle_eyes)
    return replace(base, alt=dazzled)


def card_svg(glow: float = 1.0) -> str:
    """A charged playing card (ace of spades), centred on 0,0."""
    halo = ellipse(0, 0, 0.24, 0.28, KINETIC, stroke=None, extra=f'opacity="{n(0.4 * glow)}"') if glow else ""
    face = path("M -0.11 -0.16 L 0.11 -0.16 L 0.11 0.16 L -0.11 0.16 Z", fill="#ffe3f3", sw=0.03)
    spade = path("M 0 -0.08 Q 0.09 0.0 0.05 0.04 Q 0.02 0.05 0.0 0.02 Q -0.02 0.05 -0.05 0.04 Q -0.09 0.0 0 -0.08 Z "
                 "M 0 0.02 L 0.02 0.08 L -0.02 0.08 Z", fill="#c0397f", stroke=None)
    return halo + face + spade


CAST: dict[str, Look] = {look.key: look for look in (SHANG_CHI, GAMBIT)}
PROP_LOOKS: dict[str, Look] = {look.key: look for look in (SHANG_CHI_BARE, gambit_with_rings(RING_COUNT))}
