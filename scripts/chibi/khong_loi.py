"""Kit for wordless films (phim-ngan.md, "Phim gần như không lời"): lone sounds, hard-cut
camera, love-struck twinkles, a dizzy halo, a market stall in a garden."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

from . import style as S
from .motion import Action, Effect, Event, State, ease_in_out, on_twos
from .scene import CamKey, Scene
from .svg import circle, ellipse, group, n, path, poly, rect, star_points, text

Draw = Callable[[Scene, float], str]
Framing = tuple[float, float, float]


# ── Small actions ───────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Sound(Action):
    name: str = ""

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "sfx", self.name)]


@dataclass(frozen=True)
class Flash(Action):
    """White flash plus a camera kick."""
    amp: float = 0.8
    dur: float = 0.25

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "flash", "boom", params=(("amp", self.amp),), dur=self.dur),
                Event(self.start, "shake", "boom", params=(("amp", 0.2),), dur=0.4)]


@dataclass(frozen=True)
class Slide(Action):
    """Pulled along the floor without stepping, leaning the way he goes (lean in degrees)."""
    dx: float = 0.4
    dur: float = 0.25
    lean: float = 7.0

    def during(self, st: State, lt: float) -> State:
        u = min(1.0, lt / self.dur)
        return st.with_(x=st.x + self.dx * ease_in_out(u), rot=st.rot + self.lean * (1 if self.dx > 0 else -1))

    def commit(self, st: State) -> State:
        return st.with_(x=st.x + self.dx)


def word(t: float, x: float, y: float, words: str, size: float = 0.5, life: float = 0.5) -> Effect:
    """A sound word that pops up at (x, y)."""
    return Effect(t, name="word", x=x, y=y, life=life, params=(("word", words), ("size", size)))


# ── Camera ──────────────────────────────────────────────────────────────────


class Camera:
    """Hard cuts between held framings of a vertical film; move() eases to a new one.
    wide(cx, zoom) keeps the ground line in place, face(x) frames head and shoulders."""

    def __init__(self, world_h: float = 8.0, ground: float = 0.68) -> None:
        self.world_h, self.ground = world_h, ground
        self.keys: list[CamKey] = []
        self.last: Framing | None = None

    def wide(self, cx: float, zoom: float) -> Framing:
        return (cx, -(self.ground - 0.5) * self.world_h / zoom, zoom)

    def face(self, x: float, zoom: float = 1.75) -> Framing:
        return (x, -1.25, zoom)

    def cut(self, t: float, to: Framing) -> None:
        if self.last is not None:
            self.keys.append(CamKey(t - 1 / S.FPS, *self.last))
        self.keys.append(CamKey(t - 1 / S.FPS + 1e-4 if self.last else t, *to))
        self.last = to

    def move(self, t: float, dur: float, to: Framing) -> None:
        self.keys += [CamKey(t, *self.last), CamKey(t + dur, *to)]
        self.last = to


# ── Drawings for Decor ──────────────────────────────────────────────────────


def heart(size: float = 1.0) -> str:
    return group(path("M 0 0.16 C -0.26 -0.02 -0.16 -0.20 0 -0.08 C 0.16 -0.20 0.26 -0.02 0 0.16 Z", fill="#ff5f8f",
                      sw=0.03), f"scale({n(size)})")


def twinkles(x: float, y: float, t0: float) -> Draw:
    """Four-point sparkles and small hearts popping round a love-struck head."""
    spots = ((-0.95, -0.35, 0), (0.95, -0.55, 1), (-0.70, -0.95, 1), (0.60, -1.05, 0), (-1.0, 0.35, 0), (1.0, 0.30, 0))

    def draw(scene: Scene, t: float) -> str:
        out = ""
        for i, (dx, dy, is_heart) in enumerate(spots):
            lt = on_twos(t - t0) - i * 0.09
            if lt < 0:
                continue
            k = 0.7 + 0.3 * math.sin(lt * 9 + i)
            shape = heart() if is_heart else path(poly(star_points(0, 0, 0.2, 0.06, 4)), fill="#ffe066", sw=0.025)
            out += group(shape, f"translate({n(x + dx)} {n(y + dy - 0.12 * lt)}) scale({n(k)})")
        return out
    return draw


def dizzy(name: str) -> Draw:
    """Three stars circling over the head of the actor called `name`."""
    def draw(scene: Scene, t: float) -> str:
        st = scene.actor(name).state_at(t)
        out = ""
        for i in range(3):
            a = on_twos(t) * 5 + i * math.tau / 3
            out += path(poly(star_points(st.x + 0.55 * math.cos(a), st.y - 2.25 + 0.14 * math.sin(a), 0.12, 0.055, 5)),
                        fill="#ffd43b", sw=0.025)
        return out
    return draw


def garden(scene: Scene, t: float) -> str:
    """A sunny lawn in front of a big house."""
    sky = rect(-9, -20, 27, 20, "#bfe3f2", stroke=None)
    clouds = "".join(ellipse(x, y, r, r * 0.35, S.WHITE, stroke=None) for x, y, r in ((2, -7.4, 1.0), (7.8, -8.2, 1.3)))
    house = rect(1.0, -5.4, 8.4, 5.4, "#d8b48c", sw=0.05) + path("M 0.6 -5.4 L 5.2 -7.6 L 9.8 -5.4 Z", fill="#7a4238")
    house += "".join(rect(x, y, 0.8, 1.1, "#8fbdd6", stroke="#7a4238", sw=0.06)
                     for x in (1.6, 3.0, 6.7, 8.1) for y in (-4.7, -2.9))
    hedge = "".join(circle(x * 0.75 - 4, -0.35, 0.62, "#5d9a4b", sw=0.04) for x in range(26))
    grass = rect(-9, 0, 27, 9, "#86bd62", sw=0.05)
    walk = path("M -9 0.16 L 18 0.16 L 18 0.8 L -9 0.8 Z", fill="#dcd0b8", stroke=None)
    return sky + clouds + house + hedge + grass + walk


def stall_back(x: float) -> Draw:
    """The poles; put it on layer "shadows", behind the seller."""
    poles = "".join(path(f"M {n(x + dx)} 0 L {n(x + dx)} -3.35", stroke=c, sw=w)
                    for dx in (-1.15, 1.15) for c, w in ((S.INK, 0.13), ("#c89b66", 0.075)))
    return lambda scene, t: poles


def stall_front(x: float, sign: str, price: str) -> Draw:
    """Awning, counter and sign; put it on layer "impact", in front of the seller's body."""
    x0, w = x - 1.35, 2.7
    out = "".join(path(f"M {n(x0 + i * w / 6)} -3.75 L {n(x0 + (i + 1) * w / 6)} -3.75 L {n(x0 + (i + 1) * w / 6)} -3.2 "
                       f"q {n(-w / 12)} 0.22 {n(-w / 6)} 0 Z", fill="#e23b86" if i % 2 else "#fff6ec", sw=0.035)
                  for i in range(6))
    out += rect(x0 + 0.2, -0.72, w - 0.4, 0.72, "#b9804a", sw=0.04) + rect(x0 + 0.1, -0.86, w - 0.2, 0.14, "#d9a86c", sw=0.04)
    out += rect(x0 + 0.38, -0.66, w - 0.76, 0.56, "#fff6d8", sw=0.035, rx=0.04)
    out += text(x, -0.41, sign, 0.25, "#c0397f", stroke=None) + text(x, -0.16, price, 0.22, S.INK, stroke=None)
    return lambda scene, t: out
