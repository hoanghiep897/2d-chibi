"""Effects in the same ink-outline style. World coords are D units; `lt` = seconds
since the effect started. Drawings are held on twos (Animate feel), not tweened.
"""

from __future__ import annotations

import math
import random

from . import style as S
from .svg import circle, group, n, path, poly, rect, star_points, text

SMOKE_LIGHT = "#ececec"
SMOKE_DARK = "#b4b4b8"
STAR_YELLOW = "#ffd23f"
HOLD = 2  # frames each drawing is held


def _frame(lt: float) -> int:
    return int(lt * S.FPS) // HOLD


def _pop(lt: float, grow: float = 0.12) -> float:
    """0 → 1.15 → 1 overshoot pop."""
    u = min(lt / grow, 1.0)
    return u * 1.15 if u < 1 else 1.0 + 0.15 * max(0.0, 1 - (lt - grow) / 0.08)


def smoke_cloud(x: float, y: float, lt: float, size: float = 1.0, life: float = 0.6,
                variants: int = 4) -> str:
    """Lumpy grey cloud: light face, darker rim behind, ink outline, black specks,
    small puffs flying out. 4 drawings looping, each held 2 frames (from the sample)."""
    if lt < 0 or lt > life:
        return ""
    k = _frame(lt) % variants
    rng = random.Random(k * 97 + int(x * 13))
    grow = min(lt / 0.12, 1.0)
    fade = 1.0 - max(0.0, (lt - life * 0.7) / (life * 0.3))
    s = size * (0.45 + 0.55 * grow) * (0.6 + 0.4 * fade)
    lumps = [(math.cos(a) * 0.55, math.sin(a) * 0.35 - 0.1, 0.32 + rng.uniform(-0.05, 0.06))
             for a in (i * math.tau / 8 + rng.uniform(-0.2, 0.2) for i in range(8))]
    lumps.append((0, -0.15, 0.5))
    rim = "".join(circle(lx * s, ly * s, (lr + 0.05) * s, SMOKE_DARK) for lx, ly, lr in lumps)
    face = "".join(circle(lx * s - 0.03 * s, ly * s - 0.03 * s, lr * s, SMOKE_LIGHT, stroke=None)
                   for lx, ly, lr in lumps)
    specks = "".join(path(f"M {n((rng.uniform(-.4, .4)) * s)} {n((rng.uniform(-.35, .15)) * s)} "
                          f"q {n(0.06 * s)} {n(-0.04 * s)} {n(0.12 * s)} 0", sw=0.05 * s)
                     for _ in range(3))
    puffs = ""
    for i in range(5):
        a = i * math.tau / 5 + 0.4
        d = (0.7 + lt * 2.2) * s
        puffs += circle(math.cos(a) * d, math.sin(a) * d * 0.6 - 0.1 * s, 0.08 * s * fade,
                        SMOKE_LIGHT, sw=S.DETAIL_LINE)
    return group(rim + face + specks + puffs, f"translate({n(x)} {n(y)})",
                 f'opacity="{n(max(fade, 0.0))}"')


def dust(x: float, y: float, lt: float, life: float = 0.45, spread: float = 1.0) -> str:
    """Landing dust: puffs sliding out along the ground both ways."""
    if lt < 0 or lt > life:
        return ""
    u = lt / life
    out = ""
    for side in (-1, 1):
        for i in range(3):
            d = (0.25 + i * 0.22 + u * 0.6) * spread
            r = (0.13 - i * 0.025) * (1 - u)
            if r > 0.01:
                out += circle(x + side * d, y - 0.08 - i * 0.03, r, SMOKE_LIGHT, sw=S.DETAIL_LINE)
    return out


def impact_star(x: float, y: float, lt: float, size: float = 0.5, life: float = 0.18) -> str:
    if lt < 0 or lt > life:
        return ""
    s = size * _pop(lt, 0.05)
    rot = _frame(lt) * 0.3
    outer = path(poly(star_points(x, y, s, s * 0.45, 8, rot)), fill=STAR_YELLOW, sw=0.05)
    inner = path(poly(star_points(x, y, s * 0.55, s * 0.25, 8, rot)), fill=S.WHITE, stroke=None)
    return outer + inner


def speed_lines(x: float, y: float, direction: int, lt: float, life: float = 0.3) -> str:
    """Horizontal streaks trailing behind a dashing actor (direction = travel sign)."""
    if lt < 0 or lt > life:
        return ""
    rng = random.Random(_frame(lt))
    out = ""
    for i in range(5):
        yy = y - 0.3 - i * 0.35 + rng.uniform(-0.05, 0.05)
        length = rng.uniform(0.6, 1.2)
        x0 = x - direction * (0.6 + rng.uniform(0, 0.3))
        out += path(f"M {n(x0)} {n(yy)} L {n(x0 - direction * length)} {n(yy)}",
                    stroke=S.INK, sw=0.035, extra='opacity="0.55"')
    return out


def onomatopoeia(x: float, y: float, word: str, lt: float, life: float = 0.5,
                 fill: str = STAR_YELLOW, size: float = 0.7, tilt: float = -8) -> str:
    if lt < 0 or lt > life:
        return ""
    s = _pop(lt, 0.06)
    body = text(0, 0, word, size, fill, stroke=S.INK, sw=size * 0.16)
    return group(body, f"translate({n(x)} {n(y)}) rotate({n(tilt)}) scale({n(s)})")


def lightning(x0: float, y0: float, x1: float, y1: float, lt: float, life: float = 0.3,
              seed: int = 1) -> str:
    """Zig-zag bolt from (x0, y0) down to (x1, y1); redrawn every 2 frames."""
    if lt < 0 or lt > life:
        return ""
    rng = random.Random(seed + _frame(lt))
    pts_l, pts_r = [], []
    steps = 7
    for i in range(steps + 1):
        u = i / steps
        jx = 0 if i in (0, steps) else rng.uniform(-0.35, 0.35)
        cx, cy = x0 + (x1 - x0) * u + jx, y0 + (y1 - y0) * u
        w = 0.14 * (1 - u * 0.7)
        pts_l.append((cx - w, cy))
        pts_r.append((cx + w, cy))
    shape = poly(pts_l + pts_r[::-1])
    glow = path(shape, fill="#bfe6ff", stroke="#bfe6ff", sw=0.25, extra='opacity="0.45"')
    return glow + path(shape, fill="#fff6a8", sw=0.04)


def exclaim(x: float, y: float, lt: float, life: float = 0.5) -> str:
    if lt < 0 or lt > life:
        return ""
    s = _pop(lt, 0.06)
    mark = (path("M -0.06 -0.5 L 0.06 -0.5 L 0.03 -0.12 L -0.03 -0.12 Z", fill=S.VEIN, sw=0.035)
            + circle(0, 0.0, 0.05, S.VEIN, sw=0.035))
    return group(mark, f"translate({n(x)} {n(y)}) scale({n(s)})")


def bubble(x: float, y: float, words: str, lt: float, life: float, size: float = 0.32) -> str:
    """Speech bubble anchored at the tail tip (x, y)."""
    if lt < 0 or lt > life:
        return ""
    w = max(1.0, len(words) * size * 0.62)
    h = size * 2.0
    bx, by = x - w * 0.3, y - h - 0.25
    s = _pop(lt, 0.08)
    shape = (rect(bx, by, w, h, S.WHITE, rx=h * 0.45)
             + path(f"M {n(x - 0.1)} {n(by + h - 0.02)} L {n(x)} {n(y)} L {n(x + 0.12)} {n(by + h - 0.02)}",
                    fill=S.WHITE)
             + rect(x - 0.08, by + h - 0.06, 0.18, 0.06, S.WHITE, stroke=None))
    words_svg = text(bx + w / 2, by + h * 0.66, words, size, S.INK, stroke=None,
                     family="Avenir Next, Arial", weight="700")
    return group(shape + words_svg, f"translate({n(x)} {n(y)}) scale({n(s)}) translate({n(-x)} {n(-y)})")


def screen_flash(w: float, h: float, amount: float) -> str:
    if amount <= 0:
        return ""
    return rect(0, 0, w, h, S.WHITE, stroke=None, extra=f'opacity="{n(min(amount, 1.0))}"')


def title_card(w: float, h: float, words: str, sub: str, lt: float, life: float,
               color: str = STAR_YELLOW) -> str:
    """Screen-space title that slams in, holds, then drops away."""
    if lt < 0 or lt > life:
        return ""
    s = _pop(lt, 0.1)
    out_u = max(0.0, (lt - (life - 0.2)) / 0.2)
    y = h * 0.2 + out_u * h * 0.2
    lines = words.split("\n")  # "\n" splits a long title (vertical 9:16 frames)
    # 0.78 em per letter: wide capitals (W, M) in a 7-letter title overflowed at 0.68
    size = min(h * 0.11, 0.92 * w / (0.78 * max(len(x) for x in lines)))
    main = "".join(text(0, i * size * 1.0, line, size, color, stroke=S.INK, sw=size * 0.14)
                   for i, line in enumerate(lines))
    sub_y = (len(lines) - 1) * size + size * 0.65
    subtitle = text(0, sub_y, sub, size * 0.38, S.WHITE, stroke=S.INK, sw=size * 0.08) if sub else ""
    return group(main + subtitle, f"translate({n(w / 2)} {n(y)}) rotate(-3) scale({n(s)})",
                 f'opacity="{n(1 - out_u)}"')


def wrap(words: str, max_chars: int) -> list[str]:
    lines, cur = [], ""
    for wd in words.split():
        if cur and len(cur) + 1 + len(wd) > max_chars:
            lines.append(cur)
            cur = wd
        else:
            cur = f"{cur} {wd}".strip()
    return lines + ([cur] if cur else [])


def caption(w: float, h: float, words: str, lt: float, life: float, y_frac: float = 0.8) -> str:
    """Screen-space subtitle: white bold text, ink outline, wrapped to the frame width."""
    if lt < 0 or lt > life:
        return ""
    size = min(w, h) * 0.068
    lines = wrap(words, max(8, int(0.88 * w / (size * 0.56))))
    s = 0.92 + 0.08 * min(1.0, lt / 0.08)
    body = "".join(text(0, i * size * 1.18, line, size, S.WHITE, stroke=S.INK, sw=size * 0.2, weight="800")
                   for i, line in enumerate(lines))
    y = h * y_frac - (len(lines) - 1) * size * 0.59
    return group(body, f"translate({n(w / 2)} {n(y)}) scale({n(s)})")
