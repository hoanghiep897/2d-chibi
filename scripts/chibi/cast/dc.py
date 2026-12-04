"""DC cast, redrawn in the chibi rules. Same approach as marvel.py: one or two cues
everyone knows (the S shield and curl, the bat cowl, the tiara and lasso).
"""

from __future__ import annotations

from .. import parts
from .. import style as S
from ..character import Look, Pose
from ..svg import circle, ellipse, n, path, poly, star_points
from . import common as C

DC_RED = "#c8312e"
DC_GOLD = "#f2c230"

# ── Superman ────────────────────────────────────────────────────────────────

SUPER_BLUE = "#2f5fc4"


def _superman_hair(uid: str, p: Pose) -> str:
    # the forehead curl ends above the brows (so-loi.md #4)
    curl = path("M 0.14 -0.40 Q 0.03 -0.38 0.06 -0.31 Q 0.10 -0.25 0.03 -0.22", stroke="#1d1d24", sw=0.05)
    return C.hair_cap("#1d1d24", "slick") + curl


def super_shield(x: float, y: float, k: float = 1.0) -> str:
    """The S diamond (also used by the flight trail / title)."""
    pts = [(-0.18, -0.12), (0.18, -0.12), (0.23, -0.04), (0.0, 0.20), (-0.23, -0.04)]
    outer = path(poly([(x + px * k, y + py * k) for px, py in pts]), fill=DC_RED, sw=S.DETAIL_LINE)
    inner = path(poly([(x + px * k * 0.78, y + (py + 0.01) * k * 0.78) for px, py in pts]),
                 fill=DC_GOLD, stroke=None)
    s_mark = path(f"M {n(x + 0.09 * k)} {n(y - 0.06 * k)} Q {n(x - 0.06 * k)} {n(y - 0.08 * k)} "
                  f"{n(x - 0.06 * k)} {n(y - 0.02 * k)} Q {n(x - 0.04 * k)} {n(y + 0.02 * k)} "
                  f"{n(x + 0.04 * k)} {n(y + 0.02 * k)} Q {n(x + 0.09 * k)} {n(y + 0.05 * k)} "
                  f"{n(x + 0.02 * k)} {n(y + 0.09 * k)}", stroke=DC_RED, sw=0.035 * k)
    return outer + inner + s_mark


def _superman_body(uid: str, p: Pose) -> str:
    return super_shield(0.06, -0.88) + C.belt(-0.44, DC_GOLD, 0.05)


SUPERMAN = Look(
    key="superman", name="Superman", body_fill=SUPER_BLUE, hem=DC_RED,
    body_details=_superman_body,
    hair_front=_superman_hair,
    cape=lambda u, p: C.cape(DC_RED, flare=0.08),
    tags=("bay", "sieu-nhan"),
)

# ── Batman ──────────────────────────────────────────────────────────────────

COWL = "#33363e"
BAT_GREY = "#6b6f78"

# white slit eyes: (half width, inner-top lift, outer-top lift, bottom drop)
_BAT_SLITS = {
    "binh_thuong": (0.085, 0.005, 0.045, 0.035),
    "gian": (0.09, -0.02, 0.05, 0.02),
    "buon": (0.08, 0.05, 0.0, 0.035),
}
_BAT_MOUTH = {"vui": "smile_open", "gian": "grit", "buon": "frown", "ngac_nhien": "o", "so": "wobble"}


def _bat_eyes(uid: str, p: Pose) -> str:
    """Cowl lenses carry the expression; the jaw shows the mouth (mask_eyes hides it)."""
    lx, rx, y = S.FACE_SHIFT - S.EYE_DX, S.FACE_SHIFT + S.EYE_DX, S.EYE_Y - 0.01
    out = ""
    if p.expr == "vui":
        for x in (lx, rx):
            out += path(f"M {n(x - 0.09)} {n(y + 0.03)} Q {n(x)} {n(y - 0.09)} {n(x + 0.09)} {n(y + 0.03)} Z",
                        fill=S.WHITE, sw=0.035)
    elif p.expr in ("ngac_nhien", "so"):
        r = 0.065 if p.expr == "ngac_nhien" else 0.05
        out += ellipse(lx, y, r * 1.1, r, S.WHITE, sw=0.035) + ellipse(rx, y, r * 1.1, r, S.WHITE, sw=0.035)
    else:
        w, hi, ho, hb = _BAT_SLITS.get(p.expr, _BAT_SLITS["binh_thuong"])
        for x, d in ((lx, 1), (rx, -1)):  # d points from the eye toward the nose
            pts = [(x + d * w, y - hi), (x - d * w, y - ho), (x - d * w * 0.85, y + hb), (x + d * w * 0.85, y + hb)]
            out += path(poly(pts), fill=S.WHITE, sw=0.035)
    if p.expr == "binh_thuong":
        x, my = S.FACE_SHIFT, S.MOUTH_Y
        out += path(f"M {n(x - 0.045)} {n(my + 0.01)} L {n(x + 0.045)} {n(my + 0.01)}", sw=S.DETAIL_LINE)
    else:
        out += parts.mouth(_BAT_MOUTH[p.expr])
    return out


def _bat_jaw(uid: str, p: Pose) -> str:
    """Skin of the lower face showing below the cowl (3/4 view: shifted right)."""
    jaw = path("M -0.24 0.62 L -0.22 0.16 Q -0.10 0.08 0.06 0.10 Q 0.24 0.08 0.40 0.15 L 0.44 0.62 Z",
               fill=S.SKIN, sw=S.DETAIL_LINE)
    return parts.head_clip(uid, jaw)


def _bat_ears(uid: str, p: Pose) -> str:
    out = ""
    for bx, tip in ((-0.30, (-0.30, -0.78)), (0.34, (0.38, -0.80))):
        base_l, base_r = (bx - 0.10, -0.36), (bx + 0.10, -0.36)
        out += path(poly([base_l, tip, base_r]), fill=COWL, stroke=None)
        out += path(f"M {n(base_l[0])} {n(base_l[1] - 0.04)} L {n(tip[0])} {n(tip[1])} "
                    f"L {n(base_r[0])} {n(base_r[1] - 0.04)}", sw=S.OUTLINE)
    return out


def bat_logo(x: float, y: float, k: float = 1.0) -> str:
    """Yellow oval with the black bat."""
    bat = [(-1, 0), (-0.6, -0.35), (-0.45, -0.1), (-0.2, -0.2), (-0.1, -0.45), (-0.05, -0.25),
           (0.05, -0.25), (0.1, -0.45), (0.2, -0.2), (0.45, -0.1), (0.6, -0.35), (1, 0), (0.6, 0.15),
           (0.35, 0.1), (0.15, 0.35), (0, 0.2), (-0.15, 0.35), (-0.35, 0.1), (-0.6, 0.15)]
    oval = ellipse(x, y, 0.21 * k, 0.12 * k, DC_GOLD, sw=S.DETAIL_LINE)
    return oval + path(poly([(x + bx * 0.17 * k, y + by * 0.17 * k) for bx, by in bat]), fill=S.INK, stroke=None)


def _bat_body(uid: str, p: Pose) -> str:
    pouches = "".join(path(f"M {n(x)} -0.47 L {n(x + 0.09)} -0.47 L {n(x + 0.09)} -0.38 L {n(x)} -0.38 Z",
                           fill="#d9a826", sw=S.DETAIL_LINE * 0.8) for x in (-0.30, -0.08, 0.14, 0.36))
    return bat_logo(0.06, -0.88) + C.belt(-0.47, DC_GOLD, 0.07) + pouches


def _bat_cape(uid: str, p: Pose) -> str:
    """Dark cape with a scalloped hem."""
    scallops = "".join(f"Q {n(x + 0.11)} -0.12 {n(x + 0.22)} -0.02 " for x in (-0.72, -0.50, -0.28, -0.06, 0.16, 0.38))
    d = ("M -0.40 -1.12 C -0.62 -0.80 -0.76 -0.30 -0.72 -0.02 " + scallops +
         "L 0.60 -0.02 C 0.62 -0.30 0.56 -0.80 0.40 -1.12 Z")
    return path(d, fill="#1f2026")


def batarang_svg(k: float = 1.0) -> str:
    """Thrown batarang, centred on 0, 0. Not held in the hand: dark on the dark glove
    it read as a black blob, so it only appears when thrown."""
    bat = [(-1, 0), (-0.55, -0.3), (-0.4, -0.05), (0, -0.25), (0.4, -0.05), (0.55, -0.3), (1, 0), (0, 0.3)]
    return path(poly([(x * 0.2 * k, y * 0.2 * k) for x, y in bat]), fill="#3a3d45", sw=0.03)


BATMAN = Look(
    key="batman", name="Batman", body_fill=BAT_GREY, hem="#26282e", head_fill=COWL, ear=False,
    body_details=_bat_body, face_extra=_bat_jaw, mask_eyes=_bat_eyes, headwear=_bat_ears,
    cape=_bat_cape, hand_fill="#26282e",
    tags=("tham-tu", "cong-nghe"),
)

# ── Wonder Woman ────────────────────────────────────────────────────────────

WW_BLUE = "#2347a0"


def _ww_body(uid: str, p: Pose) -> str:
    w_mark = "M -0.13 -1.00 L -0.04 -0.82 L 0.06 -0.94 L 0.16 -0.82 L 0.25 -1.00"
    emblem = path(w_mark, stroke=S.INK, sw=0.085) + path(w_mark, stroke=DC_GOLD, sw=0.05)
    skirt = path("M -0.6 -0.52 L 0.6 -0.52 L 0.6 0.1 L -0.6 0.1 Z", fill=WW_BLUE, stroke=None)
    stars = "".join(path(poly(star_points(x, y, 0.045, 0.02, 5)), fill=S.WHITE, stroke=None)
                    for x, y in ((-0.28, -0.38), (0.0, -0.30), (0.28, -0.38), (-0.14, -0.20), (0.18, -0.20)))
    return (skirt + stars + path("M -0.6 -0.52 L 0.6 -0.52", sw=S.DETAIL_LINE)
            + emblem + C.belt(-0.58, DC_GOLD, 0.06))


def _tiara(uid: str, p: Pose) -> str:
    band = path("M -0.44 -0.30 Q 0.06 -0.50 0.56 -0.30 L 0.56 -0.24 Q 0.06 -0.43 -0.44 -0.24 Z",
                fill=DC_GOLD, sw=S.DETAIL_LINE)
    star = path(poly(star_points(0.06, -0.37, 0.075, 0.035, 5)), fill=DC_RED, sw=S.DETAIL_LINE)
    return parts.head_clip(uid, band) + star


def _lasso(uid: str, p: Pose) -> str:
    """Golden rope coiled below the fist, one end hanging loose."""
    rope = ""
    for dy in (0.17, 0.22):
        rope += f'<ellipse cx="0.02" cy="{n(dy)}" rx="0.15" ry="0.075" fill="none" stroke="{{c}}" stroke-width="{{w}}"/>'
    rope_d = "M 0.15 0.22 Q 0.20 0.32 0.12 0.40"
    out = (rope.replace("{c}", S.INK).replace("{w}", "0.05") + path(rope_d, stroke=S.INK, sw=0.05)
           + rope.replace("{c}", DC_GOLD).replace("{w}", "0.028") + path(rope_d, stroke=DC_GOLD, sw=0.028))
    if p.glow:
        out = C.glow(0.02, 0.2, 0.3 * p.glow, "#ffd96b") + out
    return out


WONDER_WOMAN = Look(
    key="wonder_woman", name="Wonder Woman", body_fill=DC_RED, hem="#a82326",
    body_details=_ww_body,
    hair_back=lambda u, p: C.long_hair_back("#1d1a1c", 0.72),
    hair_front=lambda u, p: C.hair_cap("#1d1a1c", "side"),
    headwear=_tiara, prop=_lasso,
    tags=("chien-binh", "than"),
)


CAST: dict[str, Look] = {look.key: look for look in (SUPERMAN, BATMAN, WONDER_WOMAN)}
