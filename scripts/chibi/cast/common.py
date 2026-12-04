"""Shared hair / beard / costume pieces. Head-local coords unless stated."""

from __future__ import annotations

import math

from .. import style as S
from ..svg import circle, ellipse, n, path, poly, star_points


def hair_cap(color: str, style: str = "side") -> str:
    """Hair cap over the top of the head. Fringe edge stays above the brows (y < -0.2)."""
    if style == "spiky":
        pts = []
        for i in range(15):
            a = math.radians(195 + i * 150 / 14)
            r = 0.64 if i % 2 == 0 else 0.53
            pts.append((r * math.cos(a), r * math.sin(a)))
        fringe = [(0.40, -0.10), (0.32, -0.27), (0.20, -0.18), (0.08, -0.31), (-0.04, -0.20),
                  (-0.16, -0.30), (-0.28, -0.19), (-0.40, -0.05)]
        return path(poly(pts + fringe), fill=color)
    if style == "slick":
        d = ("M -0.54 0.10 C -0.60 -0.45 -0.30 -0.64 0.04 -0.62 C 0.36 -0.62 0.58 -0.42 0.54 -0.20 "
             "C 0.40 -0.31 0.15 -0.38 -0.10 -0.36 C -0.30 -0.33 -0.42 -0.20 -0.44 0.10 Z")
        return path(d, fill=color) + path("M -0.30 -0.45 Q 0.05 -0.55 0.36 -0.42", sw=S.DETAIL_LINE)
    d = ("M -0.54 0.10 C -0.62 -0.42 -0.30 -0.64 0.04 -0.62 C 0.38 -0.62 0.62 -0.40 0.55 -0.02 "
         "C 0.50 -0.16 0.42 -0.24 0.30 -0.27 C 0.16 -0.22 0.00 -0.30 -0.14 -0.30 "
         "C -0.30 -0.28 -0.40 -0.18 -0.42 0.08 Z")
    return path(d, fill=color) + path("M -0.14 -0.30 Q -0.05 -0.48 0.12 -0.56", sw=S.DETAIL_LINE)


def long_hair_back(color: str, length: float = 0.62) -> str:
    """Hair hanging behind the head onto the shoulders."""
    y = length
    d = (f"M -0.50 -0.25 C -0.66 0.05 -0.66 {n(y - 0.2)} -0.58 {n(y)} "
         f"Q -0.45 {n(y + 0.06)} -0.34 {n(y - 0.02)} Q -0.20 {n(y + 0.05)} -0.06 {n(y - 0.03)} "
         f"L 0.30 {n(y - 0.05)} Q 0.44 {n(y)} 0.52 {n(y - 0.08)} C 0.60 0.2 0.58 0.0 0.50 -0.25 Z")
    return path(d, fill=color)


def full_beard(color: str) -> str:
    d = ("M -0.42 0.14 C -0.40 0.42 -0.15 0.57 0.08 0.57 C 0.32 0.57 0.52 0.40 0.51 0.12 "
         "C 0.44 0.25 0.33 0.31 0.22 0.30 C 0.12 0.34 0.00 0.34 -0.08 0.30 "
         "C -0.22 0.31 -0.34 0.26 -0.42 0.14 Z")
    return path(d, fill=color) + path("M 0.0 0.40 q 0.04 0.06 0.08 0 M 0.18 0.42 q 0.04 0.05 0.07 0",
                                      stroke=S.darker(color, 0.3), sw=S.DETAIL_LINE * 0.8)


def goatee(color: str) -> str:
    return (path("M -0.03 0.16 Q 0.06 0.11 0.15 0.16 Q 0.06 0.15 -0.03 0.16 Z", fill=color,
                 sw=S.DETAIL_LINE * 0.7)
            + path("M 0.01 0.30 Q 0.06 0.41 0.11 0.30 Q 0.06 0.33 0.01 0.30 Z", fill=color,
                   sw=S.DETAIL_LINE * 0.7))


def chest_star(x: float, y: float, r: float, fill: str = S.WHITE) -> str:
    return path(poly(star_points(x, y, r, r * 0.45, 5)), fill=fill, sw=S.DETAIL_LINE)


def belt(y: float, color: str, h: float = 0.07) -> str:
    return path(f"M -0.6 {n(y)} L 0.6 {n(y)} L 0.6 {n(y + h)} L -0.6 {n(y + h)} Z",
                fill=color, sw=S.DETAIL_LINE)


def glow(x: float, y: float, r: float, color: str, core: str = S.WHITE) -> str:
    return (circle(x, y, r, color, stroke=None, extra='opacity="0.35"')
            + circle(x, y, r * 0.55, color, stroke=None, extra='opacity="0.6"')
            + circle(x, y, r * 0.28, core, stroke=None))


def cape(color: str, flare: float = 0.0) -> str:
    """Actor-local cape behind the body; `flare` pushes the hem back (for dashes)."""
    d = (f"M -0.40 -1.12 C -0.62 -0.80 {n(-0.72 - flare)} -0.30 {n(-0.68 - flare)} -0.02 "
         f"L 0.58 -0.02 C 0.62 -0.30 0.56 -0.80 0.40 -1.12 Z")
    return path(d, fill=color)


def lens(cx: float, cy: float, rx: float, ry: float, rot: float, color: str = S.WHITE) -> str:
    return ellipse(cx, cy, rx, ry, color, sw=0.045, extra=f'transform="rotate({n(rot)} {n(cx)} {n(cy)})"')
