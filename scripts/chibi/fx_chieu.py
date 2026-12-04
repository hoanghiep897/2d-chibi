"""Effects for signature moves. Pure drawing functions in world D units.

Energy effects (magic, beams, sparks) glow and keep a thin dark-tinted outline
instead of black ink, so they read as light. Solid things (rocks, shield,
hammer, web) keep the black ink outline like the characters.
"""

from __future__ import annotations

import math
import random

from . import style as S
from .fx import HOLD
from .svg import circle, group, n, path, poly

MAGIC = "#ff9a2e"
MAGIC_DARK = "#c45a06"
REPULSOR = "#8ff0ff"
ELECTRIC = "#ffe95c"
WEB = "#f4f4f4"


def _frame(lt: float) -> int:
    return int(lt * S.FPS) // HOLD


def magic_circle(x: float, y: float, r: float, rot: float, opacity: float = 1.0) -> str:
    """Doctor Strange style mandala: two rings, tick runes, two crossed squares."""
    if r <= 0.01:
        return ""
    ticks = "".join(
        f"M {n(x + r * 0.78 * math.cos(a))} {n(y + r * 0.78 * math.sin(a))} "
        f"L {n(x + r * 0.9 * math.cos(a))} {n(y + r * 0.9 * math.sin(a))} "
        for a in (math.radians(rot + i * 15) for i in range(24)))
    squares = "".join(
        path(poly([(x + r * 0.62 * math.cos(math.radians(rot * s + o + i * 90)),
                    y + r * 0.62 * math.sin(math.radians(rot * s + o + i * 90))) for i in range(4)]),
             stroke=MAGIC, sw=r * 0.05)
        for s, o in ((1, 0), (-1, 45)))
    glow = circle(x, y, r * 1.05, MAGIC, stroke=None, extra='opacity="0.18"')
    rings = (circle(x, y, r, "none", stroke=MAGIC_DARK, sw=r * 0.12, extra='opacity="0.6"')
             + circle(x, y, r, "none", stroke=MAGIC, sw=r * 0.07)
             + circle(x, y, r * 0.7, "none", stroke=MAGIC, sw=r * 0.04))
    body = glow + rings + path(ticks, stroke=MAGIC, sw=r * 0.04) + squares
    return group(body, extra=f'opacity="{n(opacity)}"')


def portal(x: float, y: float, r: float, lt: float, inside: str = "#9fd3ff",
           ring: str = MAGIC) -> str:
    """Ring of orange sparks around a window to somewhere else (taller than wide)."""
    if r <= 0.01:
        return ""
    rng = random.Random(_frame(lt))
    window = (f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(r * 0.62)}" ry="{n(r)}" fill="{inside}" '
              f'stroke="{MAGIC_DARK}" stroke-width="{n(r * 0.05)}"/>')
    sparks = ""
    for i in range(36):
        a = math.tau * i / 36 + lt * 6
        ex, ey = x + r * 0.62 * math.cos(a), y + r * math.sin(a)
        ln = r * rng.uniform(0.08, 0.22)
        tx, ty = -math.sin(a), math.cos(a) * 0.62
        sparks += (f"M {n(ex)} {n(ey)} L {n(ex + tx * ln + rng.uniform(-.03, .03))} "
                   f"{n(ey + ty * ln + rng.uniform(-.03, .03))} ")
    flying = "".join(circle(x + r * 0.7 * math.cos(a) * d, y + r * 1.1 * math.sin(a) * d, 0.03,
                            ELECTRIC, stroke=None)
                     for a, d in ((rng.uniform(0, math.tau), rng.uniform(1.0, 1.35)) for _ in range(8)))
    halo = (f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(r * 0.7)}" ry="{n(r * 1.08)}" fill="none" '
            f'stroke="{ring}" stroke-width="{n(r * 0.18)}" opacity="0.35"/>')
    return halo + window + path(sparks, stroke=ring, sw=0.045) + flying


def beam(x0: float, y0: float, x1: float, y1: float, width: float, color: str = REPULSOR) -> str:
    """Straight energy beam with a white core and a soft glow."""
    if width <= 0.005:
        return ""
    d = f"M {n(x0)} {n(y0)} L {n(x1)} {n(y1)}"
    return (path(d, stroke=color, sw=width * 2.4, extra='opacity="0.3"')
            + path(d, stroke=color, sw=width)
            + path(d, stroke=S.WHITE, sw=width * 0.45))


def electric_arc(x0: float, y0: float, x1: float, y1: float, lt: float, seed: int = 5,
                 color: str = ELECTRIC) -> str:
    """Jagged arc redrawn every 2 frames."""
    rng = random.Random(seed + _frame(lt))
    pts = [(x0 + (x1 - x0) * i / 8 + (0 if i in (0, 8) else rng.uniform(-.06, .06)),
            y0 + (y1 - y0) * i / 8 + (0 if i in (0, 8) else rng.uniform(-.18, .18)))
           for i in range(9)]
    d = poly(pts, closed=False)
    return (path(d, stroke="#7fd0ff", sw=0.12, extra='opacity="0.45"')
            + path(d, stroke=color, sw=0.05) + path(d, stroke=S.WHITE, sw=0.02))


def web_line(x0: float, y0: float, x1: float, y1: float, u: float) -> str:
    """Web strand growing from (x0, y0) toward (x1, y1); u = 0..1 of the way."""
    if u <= 0:
        return ""
    ex, ey = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    d = f"M {n(x0)} {n(y0)} L {n(ex)} {n(ey)}"
    return path(d, stroke=S.INK, sw=0.05) + path(d, stroke=WEB, sw=0.025)


def web_splat(x: float, y: float, r: float) -> str:
    """Web net stuck on a target: spokes and two rings."""
    spokes = "".join(f"M {n(x)} {n(y)} L {n(x + r * math.cos(a))} {n(y + r * math.sin(a))} "
                     for a in (math.tau * i / 8 + 0.2 for i in range(8)))
    rings = "".join(path(poly([(x + rr * math.cos(math.tau * i / 8 + 0.2),
                                y + rr * math.sin(math.tau * i / 8 + 0.2)) for i in range(8)]),
                         stroke=WEB, sw=0.025) for rr in (r * 0.45, r * 0.85))
    return path(spokes, stroke=S.INK, sw=0.05) + path(spokes, stroke=WEB, sw=0.025) + rings


def shockwave(x: float, lt: float, life: float = 0.6) -> str:
    """Ground rings spreading out plus rock chunks thrown up."""
    if lt < 0 or lt > life:
        return ""
    u = lt / life
    rings = "".join(f'<ellipse cx="{n(x)}" cy="0" rx="{n((0.6 + u * 3.2) * s)}" ry="{n((0.12 + u * 0.4) * s)}" '
                    f'fill="none" stroke="{S.INK}" stroke-width="0.04" opacity="{n((1 - u) * 0.8)}"/>'
                    for s in (1.0, 0.65))
    rng = random.Random(3)
    rocks = ""
    for i in range(7):
        vx, vy = rng.uniform(-3.5, 3.5), rng.uniform(4.0, 7.0)
        px, py = x + vx * lt, -(vy * lt - 9.8 * lt * lt)
        if py <= 0.05:
            s = rng.uniform(0.07, 0.14)
            rot = lt * 600 * (1 if vx > 0 else -1)
            shape = poly([(-s, -s * 0.6), (s * 0.8, -s), (s, s * 0.5), (-s * 0.6, s)])
            rocks += group(path(shape, fill="#8a7f72", sw=0.03),
                           f"translate({n(px)} {n(py)}) rotate({n(rot)})")
    crack = path(f"M {n(x - 1.2)} 0.02 L {n(x - 0.6)} 0.07 L {n(x - 0.2)} 0.01 L {n(x + 0.3)} 0.08 "
                 f"L {n(x + 0.8)} 0.02 L {n(x + 1.3)} 0.06", sw=0.035)
    return rings + crack + rocks


def dissolve_flakes(x: float, y: float, height: float, lt: float, life: float,
                    color: str = "#7a6a5c") -> str:
    """Body crumbling into flakes that drift up and away (the snap)."""
    if lt < 0 or lt > life:
        return ""
    rng = random.Random(9)
    out = ""
    for i in range(46):
        bx, by = rng.uniform(-0.45, 0.45), -rng.uniform(0.1, height)
        delay = rng.uniform(0, life * 0.5)
        tt = max(0.0, lt - delay)
        if tt <= 0:
            continue
        px = x + bx + tt * rng.uniform(0.8, 1.8)
        py = y + by - tt * rng.uniform(0.4, 1.2) + math.sin(tt * 8 + i) * 0.05
        s = rng.uniform(0.03, 0.06) * (1 - tt / life)
        if s > 0.005:
            out += path(poly([(px - s, py), (px, py - s), (px + s, py), (px, py + s)]),
                        fill=color, stroke=None, extra='opacity="0.85"')
    return out



LASSO = "#f2c230"
HEAT = "#ff3b2e"


def lasso_rope(x0: float, y0: float, x1: float, y1: float, u: float, sag: float = 0.25) -> str:
    """Golden rope flying from the hand; u = 0..1 of the way. Sags a little."""
    if u <= 0:
        return ""
    ex, ey = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    mx, my = (x0 + ex) / 2, (y0 + ey) / 2 + sag * u
    d = f"M {n(x0)} {n(y0)} Q {n(mx)} {n(my)} {n(ex)} {n(ey)}"
    return path(d, stroke=S.INK, sw=0.06) + path(d, stroke=LASSO, sw=0.032)


def lasso_loop(x: float, y: float, w: float, lt: float) -> str:
    """Two glowing loops tied round the target's body."""
    out = ""
    pulse = 0.25 + 0.1 * (_frame(lt) % 2)
    for dy in (-0.18, 0.12):
        out += (f'<ellipse cx="{n(x)}" cy="{n(y + dy)}" rx="{n(w)}" ry="{n(w * 0.22)}" fill="none" '
                f'stroke="#ffe38a" stroke-width="0.16" opacity="{n(pulse)}"/>'
                f'<ellipse cx="{n(x)}" cy="{n(y + dy)}" rx="{n(w)}" ry="{n(w * 0.22)}" fill="none" '
                f'stroke="{S.INK}" stroke-width="0.06"/>'
                f'<ellipse cx="{n(x)}" cy="{n(y + dy)}" rx="{n(w)}" ry="{n(w * 0.22)}" fill="none" '
                f'stroke="{LASSO}" stroke-width="0.032"/>')
    return out


def bracelet_burst(x: float, y: float, lt: float, life: float = 0.4) -> str:
    """Silver-gold flash and sparks when a bullet / blast hits the bracelets."""
    if lt < 0 or lt > life:
        return ""
    u = lt / life
    r = 0.15 + u * 0.55
    rng = random.Random(4)
    rays = ""
    for i in range(12):
        a = math.tau * i / 12 + rng.uniform(-0.15, 0.15)
        r0, r1 = r * 0.45, r * rng.uniform(0.85, 1.25)
        rays += (f"M {n(x + r0 * math.cos(a))} {n(y + r0 * math.sin(a))} "
                 f"L {n(x + r1 * math.cos(a))} {n(y + r1 * math.sin(a))} ")
    op = n(1 - u)
    return (circle(x, y, r * 0.6, "#fff6c9", stroke=None, extra=f'opacity="{n((1 - u) * 0.7)}"')
            + path(rays, stroke=ELECTRIC, sw=0.05, extra=f'opacity="{op}"')
            + path(rays, stroke=S.WHITE, sw=0.02, extra=f'opacity="{op}"'))
