"""Flat backgrounds in world D units (ground = y 0). Drawn wider than the frame so
camera pans and zoom-outs never show an edge."""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

from . import style as S
from .svg import circle, ellipse, path, rect

if TYPE_CHECKING:
    from .scene import Scene

PAD = 8.0


def _sky_ground(scene: "Scene", sky: str, ground: str, line: str) -> str:
    w, h = scene.world_w, scene.world_h
    return (rect(-PAD, -h - PAD, w + 2 * PAD, h + PAD, sky, stroke=None)
            + rect(-PAD, 0, w + 2 * PAD, h, ground, stroke=None)
            + path(f"M {-PAD} 0 L {w + PAD} 0", stroke=line, sw=0.04))


def hills(scene: "Scene") -> str:
    """Pale day hills, like the source video's demo scene."""
    w = scene.world_w
    out = _sky_ground(scene, "#f4f1e6", "#e7e3c9", "#c9c3a0")
    out += ellipse(w * 0.15, 0.3, 3.2, 1.6, "#d8e6c0", sw=0.035)
    out += ellipse(w * 0.85, 0.4, 3.6, 1.8, "#d1e2b6", sw=0.035)
    for bx, r in ((w * 0.1, 0.45), (w * 0.14, 0.38), (w * 0.9, 0.5)):
        out += circle(bx, -0.15, r, "#a9cf8c", sw=0.035)
    out += circle(w * 0.78, -scene.world_h * 0.62, 0.45, "#fff3c4", stroke=None)
    return out


def night_city(scene: "Scene") -> str:
    """Rooftop at night: navy sky, moon, a row of flat buildings with lit windows."""
    w, h = scene.world_w, scene.world_h
    out = _sky_ground(scene, "#2b2f55", "#4a4a5e", "#22222e")
    out += circle(w * 0.8, -h * 0.66, 0.55, "#f6f0d0", sw=0.035)
    rng = random.Random(7)
    x = -PAD
    while x < w + PAD:
        bw, bh = rng.uniform(1.0, 1.9), rng.uniform(1.6, 3.6)
        out += rect(x, -bh, bw, bh, "#3a3f6e", stroke="#1f2240", sw=0.03)
        for wx in range(int(bw / 0.45)):
            for wy in range(int((bh - 0.4) / 0.55)):
                if rng.random() < 0.45:
                    out += rect(x + 0.18 + wx * 0.45, -bh + 0.3 + wy * 0.55, 0.2, 0.26, "#ffd77a",
                                stroke=None)
        x += bw + rng.uniform(0.1, 0.4)
    out += rect(-PAD, -0.25, w + 2 * PAD, 0.25, "#5a5a70", stroke=S.INK, sw=0.035)
    return out


def plaza(scene: "Scene") -> str:
    """Daytime city square: pastel shopfronts, lamp posts, paving stones."""
    w, h = scene.world_w, scene.world_h
    out = _sky_ground(scene, "#dcecf5", "#e9e1d3", "#b9ae9a")
    rng = random.Random(5)
    colors = ("#f2c6a0", "#cfe0c3", "#f5e1a4", "#c9d6ea", "#e8b9b5")
    x = -PAD
    while x < w + PAD:
        bw, bh = rng.uniform(1.6, 2.4), rng.uniform(3.2, 4.6)
        col = rng.choice(colors)
        out += rect(x, -bh, bw, bh, col, stroke=S.INK, sw=0.035)
        out += rect(x - 0.05, -bh - 0.12, bw + 0.1, 0.14, S.darker(col, 0.2), stroke=S.INK, sw=0.03)
        for wy in range(int((bh - 1.4) / 0.8)):
            for wx in range(max(1, int((bw - 0.3) / 0.55))):
                out += rect(x + 0.25 + wx * 0.55, -bh + 0.35 + wy * 0.8, 0.3, 0.42, "#f7fbff",
                            stroke=S.INK, sw=0.025)
        out += rect(x + bw * 0.3, -1.0, bw * 0.4, 1.0, S.darker(col, 0.35), stroke=S.INK, sw=0.03)  # door
        x += bw
    out += rect(-PAD, -0.12, w + 2 * PAD, 0.12, "#d8cdb9", stroke=S.INK, sw=0.03)  # kerb
    for lx in range(int(-PAD), int(w + PAD), 4):
        out += rect(lx + 0.95, -2.6, 0.07, 2.6, "#4a4f5c", stroke=None)
        out += circle(lx + 0.985, -2.7, 0.16, "#fff3c4", sw=0.03)
    for gx in range(int(-PAD), int(w + PAD)):
        out += path(f"M {gx} 0.15 L {gx + 0.5} 1.6", stroke="#d6ccbb", sw=0.025)
    out += circle(w * 0.82, -h * 0.66, 0.5, "#fff3c4", stroke=None)
    return out
