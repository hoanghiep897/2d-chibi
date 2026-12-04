"""Marvel cast, redrawn in the chibi rules. Identity comes from one or two iconic cues
(hair, helmet, colours, the object they carry), never from exaggerated flaws.
"""

from __future__ import annotations

import math

from .. import parts
from .. import style as S
from ..character import Look, Pose
from ..fx_chieu import magic_circle
from ..svg import circle, group, n, path, poly, rect
from . import common as C

GOLD = "#e3b23c"
RED = "#c8312e"
SILVER = "#c9ccd3"

# ── Thor ────────────────────────────────────────────────────────────────────


def _thor_body(uid: str, p: Pose) -> str:
    discs = "".join(circle(x, y, 0.068, SILVER, sw=S.DETAIL_LINE)
                    for x in (-0.11, 0.17) for y in (-0.90, -0.68))
    return discs + C.belt(-0.44, "#2a2b31") + path("M 0.03 -1.1 L 0.03 -0.44", sw=S.DETAIL_LINE)


def _mjolnir(uid: str, p: Pose) -> str:
    out = rect(-0.03, -0.32, 0.06, 0.46, "#7a4a2b", sw=S.DETAIL_LINE)
    out += path("M -0.03 0.14 q 0.03 0.1 0.06 0", sw=S.DETAIL_LINE)
    out += rect(-0.17, -0.50, 0.34, 0.20, "#9aa0aa", rx=0.03)
    out += path("M -0.11 -0.50 L -0.11 -0.30 M 0.11 -0.50 L 0.11 -0.30", sw=S.DETAIL_LINE)
    if p.glow:
        out += C.glow(0, -0.40, 0.32 * p.glow, "#9fd8ff")
    return out


THOR = Look(
    key="thor", name="Thor", body_fill="#3b3f4a",
    body_details=_thor_body,
    hair_back=lambda u, p: C.long_hair_back("#e6c35c", 0.62),
    hair_front=lambda u, p: C.hair_cap("#e6c35c", "side"),
    face_extra=lambda u, p: C.full_beard("#d9b24e"),
    cape=lambda u, p: C.cape("#c3302c"),
    prop=_mjolnir,
    tags=("than", "sam-set"),
)

# ── Loki ────────────────────────────────────────────────────────────────────


def _loki_body(uid: str, p: Pose) -> str:
    collar = path("M -0.34 -1.16 L 0.06 -0.70 L 0.44 -1.16 L 0.30 -1.16 L 0.06 -0.86 "
                  "L -0.20 -1.16 Z", fill=GOLD, sw=S.DETAIL_LINE)
    panel = path("M -0.04 -0.70 L 0.16 -0.70 L 0.18 -0.44 L -0.06 -0.44 Z", fill="#1d2722",
                 sw=S.DETAIL_LINE)
    return panel + collar + C.belt(-0.44, GOLD, 0.06)


def _loki_helmet(uid: str, p: Pose) -> str:
    band = path("M -0.48 -0.16 Q 0.06 -0.42 0.52 -0.12 L 0.50 -0.01 Q 0.06 -0.29 -0.46 -0.04 Z",
                fill=GOLD)
    horn_back = path("M -0.30 -0.30 C -0.52 -0.60 -0.64 -0.96 -0.42 -1.16 "
                     "C -0.50 -0.90 -0.38 -0.62 -0.14 -0.37 Z", fill=GOLD)
    horn_front = path("M 0.10 -0.37 C -0.02 -0.72 -0.06 -1.02 0.20 -1.22 "
                      "C 0.14 -0.96 0.22 -0.64 0.34 -0.30 Z", fill=GOLD)
    return horn_back + horn_front + band


def _scepter(uid: str, p: Pose) -> str:
    staff = rect(-0.025, -0.62, 0.05, 1.0, GOLD, sw=S.DETAIL_LINE)
    blade = path("M 0 -0.62 C -0.14 -0.70 -0.14 -0.86 -0.04 -0.96 C -0.06 -0.84 -0.02 -0.74 0 -0.70 "
                 "C 0.02 -0.74 0.06 -0.84 0.04 -0.96 C 0.14 -0.86 0.14 -0.70 0 -0.62 Z",
                 fill=GOLD, sw=S.DETAIL_LINE)
    gem = circle(0, -0.72, 0.045, "#5fd0ff", sw=S.DETAIL_LINE)
    extra = C.glow(0, -0.72, 0.25 * p.glow, "#5fd0ff") if p.glow else ""
    return staff + blade + extra + gem


LOKI = Look(
    key="loki", name="Loki", body_fill="#2e5f45", skin="#f4e3de",
    body_details=_loki_body,
    hair_back=lambda u, p: C.long_hair_back("#1f1d22", 0.55),
    hair_front=lambda u, p: C.hair_cap("#1f1d22", "slick"),
    headwear=_loki_helmet,
    cape=lambda u, p: C.cape("#1f4a35"),
    prop=_scepter,
    tags=("phan-dien", "tinh-quai"),
)

# ── Hulk ────────────────────────────────────────────────────────────────────

HULK_GREEN = "#72b04f"


def _hulk_body(uid: str, p: Pose) -> str:
    line = S.darker(HULK_GREEN, 0.35)
    muscles = (path("M -0.30 -0.96 Q -0.12 -0.80 0.06 -0.93 M 0.06 -0.93 Q 0.24 -0.80 0.40 -0.96",
                    stroke=line, sw=S.DETAIL_LINE)
               + path("M 0.06 -0.80 L 0.06 -0.50 M -0.06 -0.66 L 0.0 -0.66 M 0.12 -0.66 L 0.18 -0.66",
                      stroke=line, sw=S.DETAIL_LINE))
    shorts = path(poly([(-0.6, -0.40), (-0.30, -0.45), (-0.20, -0.36), (0.0, -0.46), (0.15, -0.37),
                        (0.35, -0.45), (0.6, -0.40), (0.6, 0.1), (-0.6, 0.1)]),
                  fill="#6a3f8f", sw=S.DETAIL_LINE)
    return muscles + shorts


HULK = Look(
    key="hulk", name="Hulk", body_fill=HULK_GREEN, skin="#8cc96a", hem="#4b2a66",
    body_details=_hulk_body,
    hair_front=lambda u, p: C.hair_cap("#1f1d22", "spiky"),
    face_extra=lambda u, p: path("M -0.25 -0.17 L 0.37 -0.17", stroke=S.darker("#8cc96a", 0.3),
                                 sw=S.DETAIL_LINE * 0.8),
    hand_fill="#8cc96a", scale=1.25, hand_scale=1.35,
    tags=("khong-lo", "dap-pha"),
)

# ── Iron Man ────────────────────────────────────────────────────────────────


def _iron_body(uid: str, p: Pose) -> str:
    plate = path("M -0.22 -1.12 L 0.34 -1.12 L 0.28 -0.46 L -0.16 -0.46 Z", fill=GOLD,
                 sw=S.DETAIL_LINE)
    reactor = (C.glow(0.06, -0.88, 0.16, "#7fe3ff")
               + circle(0.06, -0.88, 0.07, "#dff9ff", sw=S.DETAIL_LINE))
    return plate + reactor + C.belt(-0.46, S.darker(RED, 0.25), 0.05)


def _repulsor(uid: str, p: Pose) -> str:
    return C.glow(0.06, 0, 0.30 * p.glow, "#9ff0ff") if p.glow else ""


IRON_MAN = Look(
    key="iron_man", name="Iron Man", body_fill=RED, hem="#8f6a1e",
    body_details=_iron_body,
    hair_front=lambda u, p: C.hair_cap("#3a2a22", "side"),
    face_extra=lambda u, p: C.goatee("#3a2a22"),
    hand_fill=RED, prop=_repulsor,
    tags=("cong-nghe",),
)

# ── Captain America ─────────────────────────────────────────────────────────


def _cap_body(uid: str, p: Pose) -> str:
    stripes = "".join(rect(-0.6 + i * 0.1, -0.62, 0.1, 0.34, RED if i % 2 == 0 else S.WHITE,
                           stroke=None) for i in range(12))
    return (stripes + path("M -0.6 -0.62 L 0.6 -0.62", sw=S.DETAIL_LINE)
            + C.chest_star(0.06, -0.86, 0.12) + C.belt(-0.28, "#7a4a2b", 0.06))


def _shield(uid: str, p: Pose) -> str:
    x = 0.10
    return (circle(x, 0, 0.30, RED) + circle(x, 0, 0.23, S.WHITE, stroke=None)
            + circle(x, 0, 0.16, RED, stroke=None) + circle(x, 0, 0.10, "#2c4a94", stroke=None)
            + C.chest_star(x, 0, 0.09))


CAPTAIN = Look(
    key="captain", name="Captain America", body_fill="#2c4a94", hem="#7b2420",
    body_details=_cap_body,
    hair_front=lambda u, p: C.hair_cap("#e6c35c", "side"),
    prop=_shield,
    tags=("lanh-dao",),
)

# ── Spider-Man ──────────────────────────────────────────────────────────────

SPIDER_RED = "#d6312f"
WEB = "#3a1414"


def _web_lines(cx: float, cy: float, k: int, r: float, rings: tuple[float, ...]) -> str:
    rays = "".join(f"M {n(cx)} {n(cy)} L {n(cx + r * math.cos(2 * math.pi * i / k))} "
                   f"{n(cy + r * math.sin(2 * math.pi * i / k))} " for i in range(k))
    out = path(rays, stroke=WEB, sw=0.012)
    for rr in rings:
        out += circle(cx, cy, rr, "none", stroke=WEB, sw=0.012)
    return out


def _spidey_mask(uid: str, p: Pose) -> str:
    return parts.head_clip(uid, _web_lines(0.06, 0.06, 10, 0.8, (0.22, 0.40)))


def _spidey_eyes(uid: str, p: Pose) -> str:
    lx, rx, y = -0.14, 0.27, -0.02
    shapes = {
        "binh_thuong": (0.15, 0.10, 18),
        "gian": (0.155, 0.07, 36),
        "buon": (0.145, 0.09, -16),
        "ngac_nhien": (0.13, 0.145, 0),
        "so": (0.11, 0.15, -8),
    }
    if p.expr == "vui":
        return (path(f"M {n(lx - 0.15)} {n(y + 0.05)} Q {n(lx)} {n(y - 0.17)} {n(lx + 0.15)} {n(y + 0.04)} Z",
                     fill=S.WHITE, sw=0.045)
                + path(f"M {n(rx - 0.15)} {n(y + 0.05)} Q {n(rx)} {n(y - 0.17)} {n(rx + 0.15)} {n(y + 0.04)} Z",
                       fill=S.WHITE, sw=0.045))
    erx, ery, rot = shapes.get(p.expr, shapes["binh_thuong"])
    return C.lens(lx, y, erx, ery, rot) + C.lens(rx, y, erx, ery, -rot)


def _spidey_body(uid: str, p: Pose) -> str:
    blue = "#2f5fb3"
    sides = (path("M -0.6 -1.3 L -0.22 -1.3 L -0.12 -0.45 L -0.6 -0.45 Z", fill=blue, stroke=None)
             + path("M 0.36 -1.3 L 0.6 -1.3 L 0.6 -0.45 L 0.26 -0.45 Z", fill=blue, stroke=None)
             + path("M -0.6 -0.45 L 0.6 -0.45 L 0.6 0.1 L -0.6 0.1 Z", fill=blue, stroke=None))
    web = _web_lines(0.06, -0.86, 8, 0.4, (0.18,))
    spider = (path("M 0.06 -0.93 L 0.06 -0.79", stroke=S.INK, sw=0.05)
              + path("M -0.03 -0.95 L 0.06 -0.88 L 0.15 -0.95 M -0.03 -0.77 L 0.06 -0.84 L 0.15 -0.77",
                     stroke=S.INK, sw=0.018))
    return web + sides + spider + path("M -0.6 -0.45 L 0.6 -0.45", sw=S.DETAIL_LINE)


SPIDER_MAN = Look(
    key="spider_man", name="Spider-Man", body_fill=SPIDER_RED, head_fill=SPIDER_RED,
    hem="#8c1f1d", ear=False,
    body_details=_spidey_body, face_extra=_spidey_mask, mask_eyes=_spidey_eyes,
    hand_fill=SPIDER_RED,
    tags=("nhanh-nhen",),
)

# ── Black Widow ─────────────────────────────────────────────────────────────


def _widow_body(uid: str, p: Pose) -> str:
    zip_line = path("M 0.06 -1.1 L 0.06 -0.46", stroke="#8a8d96", sw=S.DETAIL_LINE)
    buckle = (circle(0.06, -0.42, 0.06, RED, sw=S.DETAIL_LINE)
              + path("M 0.03 -0.45 L 0.09 -0.45 L 0.03 -0.39 L 0.09 -0.39 Z", fill=S.INK,
                     stroke=None))
    return zip_line + C.belt(-0.45, "#8a8d96", 0.06) + buckle


BLACK_WIDOW = Look(
    key="black_widow", name="Black Widow", body_fill="#26262c",
    body_details=_widow_body,
    hair_back=lambda u, p: C.long_hair_back("#b8442e", 0.50),
    hair_front=lambda u, p: C.hair_cap("#b8442e", "side"),
    tags=("diep-vien",),
)

# ── Thanos ──────────────────────────────────────────────────────────────────


def _thanos_body(uid: str, p: Pose) -> str:
    armor = path("M -0.42 -1.18 L 0.52 -1.18 L 0.44 -0.72 Q 0.06 -0.60 -0.32 -0.72 Z", fill=GOLD,
                 sw=S.DETAIL_LINE)
    return armor + C.belt(-0.46, GOLD, 0.07)


def _gauntlet(uid: str, p: Pose) -> str:
    gems = ("#4f8cff", "#ff4f4f", "#b05cff", "#3fd06a", "#ffcf3f")
    out = "".join(circle(-0.07 + i * 0.035, -0.06 + abs(i - 2) * 0.012, 0.018, g, sw=0.008)
                  for i, g in enumerate(gems))
    out += circle(0.0, 0.03, 0.03, "#ff9a3f", sw=0.01)
    if p.glow:
        out = C.glow(0, 0, 0.35 * p.glow, "#ffd27f") + out
    return out


THANOS = Look(
    key="thanos", name="Thanos", body_fill="#34497f", skin="#9b7cb8",
    body_details=_thanos_body,
    face_extra=lambda u, p: path("M -0.04 0.33 L -0.03 0.43 M 0.07 0.35 L 0.07 0.46 M 0.18 0.33 L 0.17 0.43",
                                 stroke=S.darker("#9b7cb8", 0.35), sw=S.DETAIL_LINE),
    hand_fill=GOLD, prop=_gauntlet, scale=1.15, hand_scale=1.15,
    tags=("phan-dien", "khong-lo"),
)

# ── Doctor Strange ──────────────────────────────────────────────────────────

STRANGE_BLUE = "#2f4f8f"
CLOAK_RED = "#b3302c"


def _strange_hair(uid: str, p: Pose) -> str:
    # grey streaks drawn as strands inside the hair, above the ear (a filled patch read as a box)
    grey_temple = path("M -0.50 -0.34 Q -0.47 -0.18 -0.44 -0.06 M -0.43 -0.40 Q -0.41 -0.26 -0.40 -0.14",
                       stroke="#c9c6c0", sw=0.04)
    return C.hair_cap("#2b2320", "slick") + grey_temple


def _strange_beard() -> str:
    """Van Dyke: solid mustache + pointed chin tuft, NOT joined at the sides
    (joined sides make a skin ring that reads as an open 'O' mouth)."""
    ink = "#2b2320"
    mustache = path("M -0.04 0.17 Q 0.06 0.10 0.16 0.17 Q 0.12 0.15 0.06 0.155 Q 0.0 0.15 -0.04 0.17 Z",
                    fill=ink, sw=S.DETAIL_LINE * 0.6)
    tuft = path("M -0.01 0.29 Q 0.06 0.33 0.13 0.29 Q 0.11 0.40 0.06 0.44 Q 0.01 0.40 -0.01 0.29 Z",
                fill=ink, sw=S.DETAIL_LINE * 0.6)
    return mustache + tuft


def _strange_body(uid: str, p: Pose) -> str:
    wrap = path("M -0.40 -1.15 L 0.06 -0.62 L 0.52 -1.15 L 0.38 -1.15 L 0.06 -0.80 "
                "L -0.26 -1.15 Z", fill="#25406f", sw=S.DETAIL_LINE)
    sash = (C.belt(-0.58, "#8a5a2b", 0.16) + C.belt(-0.50, "#5e3a1c", 0.04))
    amulet = (circle(0.06, -0.94, 0.075, GOLD, sw=S.DETAIL_LINE)
              + path("M 0.01 -0.94 Q 0.06 -0.98 0.11 -0.94 Q 0.06 -0.90 0.01 -0.94 Z",
                     fill="#3fd06a", sw=0.012))
    if p.glow:
        amulet = C.glow(0.06, -0.94, 0.22 * p.glow, "#5cf08a") + amulet
    return wrap + sash + amulet


def _cloak(uid: str, p: Pose) -> str:
    collar = (path("M -0.36 -1.10 C -0.50 -1.25 -0.60 -1.45 -0.58 -1.62 C -0.48 -1.50 -0.40 -1.38 "
                   "-0.24 -1.22 Z", fill=CLOAK_RED)
              + path("M 0.44 -1.10 C 0.58 -1.25 0.66 -1.45 0.64 -1.60 C 0.54 -1.48 0.46 -1.36 "
                     "0.30 -1.20 Z", fill=CLOAK_RED))
    return C.cape(CLOAK_RED) + collar


def _strange_spell(uid: str, p: Pose) -> str:
    return magic_circle(0.0, 0.0, 0.26 * p.glow, p.glow * 400) if p.glow else ""


DOCTOR_STRANGE = Look(
    key="doctor_strange", name="Doctor Strange", body_fill=STRANGE_BLUE, hem="#1c2f55",
    body_details=_strange_body,
    hair_front=_strange_hair,
    face_extra=lambda u, p: _strange_beard(),
    cape=_cloak, prop=_strange_spell,
    tags=("phap-su",),
)


def mjolnir_svg(glow: float = 0.0) -> str:
    """Thor's hammer on its own (hand-local), for throws."""
    return _mjolnir("fx", Pose(glow=glow))


def shield_svg() -> str:
    """Cap's shield on its own (centred on 0, 0), for throws."""
    return group(_shield("fx", Pose()), "translate(-0.10 0)")


CAST: dict[str, Look] = {look.key: look for look in (
    THOR, LOKI, HULK, IRON_MAN, CAPTAIN, SPIDER_MAN, BLACK_WIDOW, THANOS, DOCTOR_STRANGE)}
