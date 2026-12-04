"""Tiny SVG string helpers. Everything returns a string fragment."""

from __future__ import annotations

from .style import INK, OUTLINE


def n(v: float) -> str:
    """Format a number compactly for SVG attributes."""
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _stroke(stroke: str | None, sw: float) -> str:
    if stroke is None:
        return 'stroke="none"'
    return (f'stroke="{stroke}" stroke-width="{n(sw)}" '
            'stroke-linejoin="round" stroke-linecap="round"')


def circle(cx: float, cy: float, r: float, fill: str, stroke: str | None = INK,
           sw: float = OUTLINE, extra: str = "") -> str:
    return (f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{fill}" '
            f'{_stroke(stroke, sw)} {extra}/>')


def ellipse(cx: float, cy: float, rx: float, ry: float, fill: str,
            stroke: str | None = INK, sw: float = OUTLINE, extra: str = "") -> str:
    return (f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}" '
            f'fill="{fill}" {_stroke(stroke, sw)} {extra}/>')


def path(d: str, fill: str = "none", stroke: str | None = INK, sw: float = OUTLINE,
         extra: str = "") -> str:
    return f'<path d="{d}" fill="{fill}" {_stroke(stroke, sw)} {extra}/>'


def rect(x: float, y: float, w: float, h: float, fill: str, stroke: str | None = INK,
         sw: float = OUTLINE, rx: float = 0.0, extra: str = "") -> str:
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(rx)}" '
            f'fill="{fill}" {_stroke(stroke, sw)} {extra}/>')


def group(content: str, transform: str = "", extra: str = "") -> str:
    t = f' transform="{transform}"' if transform else ""
    return f"<g{t} {extra}>{content}</g>"


def clip(uid: str, shape_d: str, content: str) -> str:
    """Draw `content` clipped to the path `shape_d` (unique id per actor)."""
    return (f'<clipPath id="{uid}"><path d="{shape_d}"/></clipPath>'
            f'<g clip-path="url(#{uid})">{content}</g>')


def poly(points: list[tuple[float, float]], closed: bool = True) -> str:
    """Path data through the points."""
    d = "M " + " L ".join(f"{n(x)} {n(y)}" for x, y in points)
    return d + (" Z" if closed else "")


def star_points(cx: float, cy: float, r_out: float, r_in: float, k: int,
                rot: float = 0.0) -> list[tuple[float, float]]:
    import math
    pts = []
    for i in range(k * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + math.pi * i / k - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def text(x: float, y: float, s: str, size: float, fill: str, stroke: str | None = INK,
         sw: float = 0.0, anchor: str = "middle", weight: str = "900",
         family: str = "Avenir Next, Arial", extra: str = "") -> str:
    """Outlined text: cairosvg ignores paint-order, so the stroke is a second copy below.
    The font must cover Vietnamese; Arial Black does not (so-loi.md #7)."""
    safe = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    base = (f'x="{n(x)}" y="{n(y)}" font-size="{n(size)}" font-family="{family}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}')
    under = ""
    if stroke and sw:
        under = (f'<text {base} fill="{stroke}" stroke="{stroke}" stroke-width="{n(sw)}" '
                 f'stroke-linejoin="round">{safe}</text>')
    return f'{under}<text {base} fill="{fill}">{safe}</text>'
