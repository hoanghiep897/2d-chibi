"""Shared body parts. Every character calls these; fix a part here and the cast follows.

Coordinates: D units. Body parts use the actor origin (bottom centre of the body).
Face parts use head-local coords (origin = head centre).
"""

from __future__ import annotations

from . import style as S
from .svg import circle, clip, ellipse, n, path

# ── Body ────────────────────────────────────────────────────────────────────


def body_shape(top: float = S.BODY_TOP, tw: float = S.BODY_TOP_W,
               bw: float = S.BODY_BOT_W) -> str:
    """Path data of the tube body: a soft trapezoid, rounded at all corners."""
    rt, rb = S.BODY_R_TOP, S.BODY_R_BOT
    x1, x2, x3, x4 = -tw / 2, tw / 2, bw / 2, -bw / 2
    y1, y2 = top, 0.0
    h = y2 - y1
    sx = (x3 - x2) / h  # side slope
    return (
        f"M {n(x1 + rt)} {n(y1)} L {n(x2 - rt)} {n(y1)} "
        f"Q {n(x2)} {n(y1)} {n(x2 + sx * rt)} {n(y1 + rt)} "
        f"L {n(x3 - sx * rb)} {n(y2 - rb)} Q {n(x3)} {n(y2)} {n(x3 - rb)} {n(y2)} "
        f"L {n(x4 + rb)} {n(y2)} Q {n(x4)} {n(y2)} {n(x4 + sx * rb)} {n(y2 - rb)} "
        f"L {n(x1 - sx * rt)} {n(y1 + rt)} Q {n(x1)} {n(y1)} {n(x1 + rt)} {n(y1)} Z"
    )


def body(uid: str, fill: str, details: str = "", hem: str | None = None,
         shade: bool = True) -> str:
    """Body tube with clothing `details` clipped inside it, then the outline on top."""
    d = body_shape()
    inner = f'<path d="{d}" fill="{fill}"/>'
    if shade:
        inner += path(f"M -0.6 -1.4 L {n(-S.BODY_BOT_W / 2 + S.SHADE_W)} -1.4 "
                      f"L {n(-S.BODY_BOT_W / 2 + S.SHADE_W)} 0.1 L -0.6 0.1 Z",
                      fill=S.darker(fill, 0.12), stroke=None)
    inner += details
    inner += path(f"M -0.6 {n(-S.HEM_H)} L 0.6 {n(-S.HEM_H)} L 0.6 0.1 L -0.6 0.1 Z",
                  fill=hem or S.darker(fill, 0.35), stroke=None)
    inner += path(f"M -0.6 {n(-S.HEM_H)} L 0.6 {n(-S.HEM_H)}", sw=S.DETAIL_LINE)
    return clip(f"{uid}-body", d, inner) + path(d)


# ── Head ────────────────────────────────────────────────────────────────────


def head(skin: str, cy: float = S.HEAD_CY) -> str:
    return circle(0, cy, S.HEAD_R, skin)


def ear(skin: str) -> str:
    """Back ear (left side). Drawn before the head so the head overlaps it."""
    return (circle(S.EAR_X, S.EAR_Y, S.EAR_R, skin)
            + path(f"M {n(S.EAR_X - 0.03)} {n(S.EAR_Y - 0.03)} "
                   f"Q {n(S.EAR_X + 0.02)} {n(S.EAR_Y)} {n(S.EAR_X - 0.02)} {n(S.EAR_Y + 0.04)}",
                   sw=S.DETAIL_LINE))


def head_clip(uid: str, content: str) -> str:
    """Clip hair fringes etc. to the head circle (head-local coords)."""
    r = S.HEAD_R
    d = f"M {n(-r)} 0 A {n(r)} {n(r)} 0 1 0 {n(r)} 0 A {n(r)} {n(r)} 0 1 0 {n(-r)} 0 Z"
    return clip(f"{uid}-head", d, content)


# ── Face ────────────────────────────────────────────────────────────────────


def _eye_bean(x: float, y: float, rx: float = S.EYE_RX, ry: float = S.EYE_RY) -> str:
    return (ellipse(x, y, rx, ry, S.INK, stroke=None)
            + circle(x + rx * 0.35, y - ry * 0.4, rx * 0.38, S.WHITE, stroke=None))


def _eye_ring(x: float, y: float, pupil: float) -> str:
    return circle(x, y, 0.075, S.WHITE, sw=S.DETAIL_LINE) + circle(x, y, pupil, S.INK, stroke=None)


def _brow(x: float, y: float, tilt: float) -> str:
    """tilt > 0 lowers the inner end (angry), tilt < 0 raises it (sad)."""
    half = S.BROW_LEN / 2
    inner = 1 if x > S.FACE_SHIFT else -1  # inner end points to face centre
    xi, xo = x - inner * half, x + inner * half
    return path(f"M {n(xo)} {n(y - tilt * 0.5)} L {n(xi)} {n(y + tilt * 0.5)}", sw=S.BROW_W)


def _mouth(kind: str) -> str:
    x, y = S.FACE_SHIFT, S.MOUTH_Y
    if kind == "smile_open":
        return path(f"M {n(x - 0.06)} {n(y - 0.02)} L {n(x + 0.06)} {n(y - 0.02)} "
                    f"Q {n(x + 0.05)} {n(y + 0.08)} {n(x)} {n(y + 0.08)} "
                    f"Q {n(x - 0.05)} {n(y + 0.08)} {n(x - 0.06)} {n(y - 0.02)} Z",
                    fill="#9b2f3a", sw=S.DETAIL_LINE)
    if kind == "frown":
        return path(f"M {n(x - 0.045)} {n(y + 0.03)} Q {n(x)} {n(y - 0.03)} {n(x + 0.045)} {n(y + 0.03)}",
                    sw=S.DETAIL_LINE)
    if kind == "grit":
        return path(f"M {n(x - 0.05)} {n(y + 0.02)} Q {n(x)} {n(y - 0.025)} {n(x + 0.05)} {n(y + 0.02)}",
                    sw=S.DETAIL_LINE)
    if kind == "o":
        return ellipse(x, y + 0.01, 0.028, 0.038, "#5a2430", sw=S.DETAIL_LINE)
    if kind == "talk":  # open mid-word
        return ellipse(x, y + 0.01, 0.034, 0.03, "#5a2430", sw=S.DETAIL_LINE)
    if kind == "talk_wide":  # shouting / excited
        return path(f"M {n(x - 0.05)} {n(y - 0.015)} L {n(x + 0.05)} {n(y - 0.015)} "
                    f"Q {n(x + 0.045)} {n(y + 0.065)} {n(x)} {n(y + 0.065)} "
                    f"Q {n(x - 0.045)} {n(y + 0.065)} {n(x - 0.05)} {n(y - 0.015)} Z",
                    fill="#9b2f3a", sw=S.DETAIL_LINE)
    if kind == "closed":
        return path(f"M {n(x - 0.035)} {n(y + 0.01)} L {n(x + 0.035)} {n(y + 0.01)}", sw=S.DETAIL_LINE)
    if kind == "wobble":
        return path(f"M {n(x - 0.06)} {n(y + 0.01)} q 0.02 -0.03 0.04 0 q 0.02 0.03 0.04 0 "
                    f"q 0.02 -0.03 0.04 0", sw=S.DETAIL_LINE)
    return ""


mouth = _mouth  # public: masked looks that show the mouth draw it themselves


DEFAULT_MOUTH = {"vui": "smile_open", "gian": "grit", "buon": "frown", "ngac_nhien": "o", "so": "wobble"}


def face(expr: str, eyes: str = "bean", mouth: str = "") -> str:
    """Six expressions, carried mostly by eyes and brows. Mouth stays tiny.
    `mouth` overrides the expression's own mouth (lip flap while talking)."""
    lx, rx = S.FACE_SHIFT - S.EYE_DX, S.FACE_SHIFT + S.EYE_DX
    ey, by = S.EYE_Y, S.BROW_Y
    out = []
    if expr == "vui":
        for x in (lx, rx):
            out.append(path(f"M {n(x - 0.055)} {n(ey + 0.02)} Q {n(x)} {n(ey - 0.06)} "
                            f"{n(x + 0.055)} {n(ey + 0.02)}", sw=0.034))
        out += [ellipse(lx - 0.05, ey + 0.12, 0.07, 0.035, S.BLUSH, stroke=None, extra='opacity="0.8"'),
                ellipse(rx + 0.05, ey + 0.12, 0.07, 0.035, S.BLUSH, stroke=None, extra='opacity="0.8"'),
                _brow(lx, by - 0.03, -0.01), _brow(rx, by - 0.03, -0.01)]
    elif expr == "gian":
        out += [_eye_bean(lx, ey + 0.01, ry=S.EYE_RY * 0.85), _eye_bean(rx, ey + 0.01, ry=S.EYE_RY * 0.85),
                _brow(lx, by + 0.02, 0.07), _brow(rx, by + 0.02, 0.07)]
    elif expr == "buon":
        out += [_eye_bean(lx, ey + 0.01), _eye_bean(rx, ey + 0.01),
                _brow(lx, by, -0.06), _brow(rx, by, -0.06),
                path(f"M {n(lx)} {n(ey + 0.08)} q -0.035 0.06 0 0.085 q 0.035 -0.025 0 -0.085 Z",
                     fill=S.TEAR, sw=S.DETAIL_LINE * 0.8)]
    elif expr == "ngac_nhien":
        out += [_eye_ring(lx, ey, 0.032), _eye_ring(rx, ey, 0.032),
                _brow(lx, by - 0.07, 0.0), _brow(rx, by - 0.07, 0.0)]
    elif expr == "so":
        out += [circle(0, 0, S.HEAD_R - S.OUTLINE / 2, "#c9b8ef", stroke=None, extra='opacity="0.30"'),
                _eye_ring(lx, ey, 0.022), _eye_ring(rx, ey, 0.022),
                _brow(lx, by - 0.05, -0.05), _brow(rx, by - 0.05, -0.05)]
    else:  # binh_thuong
        out += [_eye_bean(lx, ey), _eye_bean(rx, ey),
                _brow(lx, by, 0.0), _brow(rx, by, 0.0)]
    if eyes == "none":  # masked heroes draw their own eyes and mouth; keep only extras
        return "".join(o for o in out if "opacity" in o or S.TEAR in o or "#c9b8ef" in o)
    out.append(_mouth(mouth or DEFAULT_MOUTH.get(expr, "")))
    return "".join(out)


def expression_marks(expr: str) -> str:
    """Symbols that ride on the head: vein, sweat, fear lines (head-local)."""
    if expr == "gian":
        x, y = 0.30, -0.30
        return "".join(path(f"M {n(x + dx)} {n(y + dy)} q {n(qx)} {n(qy)} {n(ex)} {n(ey)}",
                            stroke=S.VEIN, sw=0.035)
                       for dx, dy, qx, qy, ex, ey in (
                           (-0.06, -0.02, 0.03, 0.0, 0.04, -0.05), (0.02, -0.06, 0.0, 0.03, 0.05, 0.04),
                           (0.06, 0.02, -0.03, 0.0, -0.04, 0.05), (-0.02, 0.06, 0.0, -0.03, -0.05, -0.04)))
    if expr == "so":
        lines = "".join(path(f"M {n(x)} -0.30 L {n(x)} -0.16", stroke=S.FEAR, sw=0.03)
                        for x in (-0.12, -0.02, 0.08))
        sweat = path("M 0.40 -0.12 q -0.04 0.07 0 0.1 q 0.04 -0.03 0 -0.1 Z", fill=S.TEAR,
                     sw=S.DETAIL_LINE * 0.8)
        return lines + sweat
    if expr == "ngac_nhien":
        return path("M 0.42 -0.42 l 0.03 -0.12 M 0.50 -0.36 l 0.1 -0.07 M 0.53 -0.25 l 0.12 0",
                    sw=0.03)
    return ""


# ── Hands ───────────────────────────────────────────────────────────────────


def hand(x: float, y: float, fill: str, r: float = S.HAND_R) -> str:
    """A plain disc. Detailed fists clash with the style (see so-loi.md #1)."""
    return circle(x, y, r, fill) + path(
        f"M {n(x - r * 0.35)} {n(y - r * 0.15)} Q {n(x - r * 0.1)} {n(y + r * 0.25)} "
        f"{n(x + r * 0.3)} {n(y + r * 0.2)}", stroke=S.darker(fill, 0.3), sw=S.DETAIL_LINE * 0.7)


def shadow(width: float = 0.9) -> str:
    return ellipse(0, 0.01, width / 2, 0.06, "#000000", stroke=None, extra='opacity="0.10"')
