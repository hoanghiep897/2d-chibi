"""Signature moves for the third Marvel file (Shang-Chi, Gambit).

Imported at the bottom of chieu.py, so `from chibi.chieu import RingBarrage` works.
Moves that land several times have `.hits` (every landing) as well as `.hit` (the first).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .cast.marvel3 import KINETIC, RING_COUNT, RING_GLOW, card_svg, ring_svg
from .fx_registry import register_fx
from .motion import Action, Event, State, ease_in_out, ease_out, hand_world, held_u, on_twos
from .svg import circle, group, n, path, poly, star_points

BODY_MID = -1.1
ORBIT_R = 1.35


# ── Shang-Chi: flurry, the rings rise, the rings fly ────────────────────────


@dataclass(frozen=True)
class Flurry(Action):
    """Rapid punches, left and right hand in turn. `words` pop up on every third hit."""
    count: int = 8
    gap: float = 1 / 8        # 3 frames per punch
    dur: float = 1.0
    sound: str = "punch"
    words: tuple[str, ...] = ("BAM!", "POW!", "WHAM!")

    def __post_init__(self) -> None:
        object.__setattr__(self, "dur", self.count * self.gap)

    @property
    def hits(self) -> tuple[float, ...]:
        return tuple(self.start + (i + 0.5) * self.gap for i in range(self.count))

    @property
    def hit(self) -> float:
        return self.hits[0]

    def during(self, st: State, lt: float) -> State:
        i = min(self.count - 1, int(lt / self.gap))
        out = lt - i * self.gap > self.gap * 0.3
        high = -0.55 + 0.25 * (i % 3)
        front = (0.55, high) if out and i % 2 == 0 else (-0.05, -0.2)
        back = (1.65, high) if out and i % 2 else (0.45, -0.25)
        return st.with_(rot=st.rot + 5 * st.facing).posed(hand_front=front, hand_back=back, show_back_hand=True)

    def events(self, st: State) -> list[Event]:
        out = []
        for i, t in enumerate(self.hits):
            hx, hy = hand_world(st, 0.68, -0.55 + 0.25 * (i % 3))
            out += [Event(t, "fx", "star", hx, hy, dur=0.1, params=(("size", 0.38),)), Event(t, "sfx", self.sound),
                    Event(t, "shake", "hit", params=(("amp", 0.05),), dur=0.1)]
            if i % 3 == 0 and self.words:
                out.append(Event(t, "fx", "word", hx, hy - 1.0 - 0.2 * (i % 2), dur=0.36,
                                 params=(("word", self.words[(i // 3) % len(self.words)]), ("size", 0.42))))
        return out


def orbit_pos(i: int, x: float, y: float, lt: float) -> tuple[float, float]:
    """Where ring i floats, lt seconds after the rings left the arm: a wheel turning behind the body."""
    r = ORBIT_R * ease_out(min(1.0, lt / 0.4))
    a = i / RING_COUNT * math.tau + 2.4 * lt
    return x + r * math.cos(a), y + BODY_MID + r * math.sin(a)


@dataclass(frozen=True)
class RingOrbit(Action):
    """The ten rings leave his arm and wheel round him, glowing. Follow with RingBarrage."""
    dur: float = 1.5

    def during(self, st: State, lt: float) -> State:
        lift = min(1.0, on_twos(lt) / 0.4)
        return st.with_(y=st.y - 0.12 * lift).posed(show_prop=False, show_back_hand=True, expr="gian",
                                                    hand_front=(0.05, -0.35 * lift), hand_back=(-0.05, -0.41 * lift))

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "ring_orbit", dur=self.dur, follow=True),
                Event(self.start, "sfx", "charge"), Event(self.start + 0.4, "sfx", "magic")]


@register_fx("ring_orbit", "fx_under")
def _ring_orbit(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    st = actor.state_at(t)
    lt = on_twos(t - e.t)
    aura = circle(st.x, st.y + BODY_MID, ORBIT_R, "none", stroke=RING_GLOW, sw=0.05,
                  extra=f'opacity="{n(min(0.5, lt))}"')
    return aura + "".join(ring_svg(*orbit_pos(i, st.x, st.y, lt), 0.15, 0.15, 1.0) for i in range(RING_COUNT))


@dataclass(frozen=True)
class RingBarrage(Action):
    """All ten rings shoot at (to_x, to_y), one after another. `orbit_for` = how long they have been
    wheeling (RingOrbit.dur), so they leave from the right spots. `quiet` = no impact (they fly out of
    frame, or someone catches them)."""
    to_x: float = 8.0
    to_y: float = -1.0
    gap: float = 1 / 12
    flight: float = 0.35
    orbit_for: float = 1.5
    quiet: bool = False
    dur: float = 1.2

    def __post_init__(self) -> None:
        object.__setattr__(self, "dur", (RING_COUNT - 1) * self.gap + self.flight)

    @property
    def hits(self) -> tuple[float, ...]:
        return tuple(self.start + i * self.gap + self.flight for i in range(RING_COUNT))

    @property
    def hit(self) -> float:
        return self.hits[0]

    def during(self, st: State, lt: float) -> State:
        k = min(1.0, on_twos(lt) / 0.12)
        return st.with_(rot=st.rot + 6 * st.facing * k).posed(show_prop=False, show_back_hand=True, expr="gian",
                                                              hand_front=(0.4 * k, -0.25), hand_back=(1.2 * k, -0.45))

    def events(self, st: State) -> list[Event]:
        out = [Event(self.start, "fx", "rings_fly", st.x, st.y, dur=self.dur,
                     params=(("tx", self.to_x), ("ty", self.to_y), ("gap", self.gap), ("flight", self.flight),
                             ("orbit", self.orbit_for)))]
        out += [Event(self.start + i * self.gap, "sfx", "whoosh") for i in range(0, RING_COUNT, 2)]
        if self.quiet:
            return out
        for i, t in enumerate(self.hits):
            y = self.to_y + 0.3 * math.sin(i * 2.1)
            out += [Event(t, "fx", "star", self.to_x, y, dur=0.12, params=(("size", 0.45),)),
                    Event(t, "sfx", f"ting{i}"), Event(t, "sfx", "punch"),
                    Event(t, "shake", "hit", params=(("amp", 0.08),), dur=0.12)]
        return out


def ring_streak(x: float, y: float, dx: float, dy: float) -> str:
    """A flying ring seen half edge-on with a light trail behind it; (dx, dy) = where the trail points."""
    trail = path(f"M {n(x)} {n(y)} l {n(dx)} {n(dy)}", stroke=RING_GLOW, sw=0.16, extra='opacity="0.35"')
    return trail + ring_svg(x, y, 0.06, 0.15, 1.0)


@register_fx("rings_fly", "front")
def _rings_fly(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    gap, flight, orbit = (float(e.param(k)) for k in ("gap", "flight", "orbit"))
    tx, ty = float(e.param("tx")), float(e.param("ty"))
    lt, out = t - e.t, ""
    for i in range(RING_COUNT):
        u = (lt - i * gap) / flight
        x0, y0 = orbit_pos(i, e.x, e.y, orbit + min(lt, i * gap))
        if u < 0:
            out += ring_svg(x0, y0, 0.15, 0.15, 1.0)
        elif u < 1:
            k = u * u
            back = -0.8 * min(1.0, u * 3) * (1 if tx > x0 else -1)
            out += ring_streak(x0 + (tx - x0) * k, y0 + (ty - y0) * k, back, 0.0)
    return out


# ── Gambit: staff spin, charged cards ───────────────────────────────────────


@dataclass(frozen=True)
class StaffSpin(Action):
    """Spin the staff in front of him until it blurs into a pink disc."""
    turns: int = 3
    dur: float = 1.0

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        rot = 360 * self.turns * ease_in_out(u)
        return st.posed(prop_rot=rot, hand_front=(-0.12, -0.25), glow=math.sin(math.pi * u))

    def events(self, st: State) -> list[Event]:
        return [Event(self.start + (i + 0.3) * self.dur / self.turns, "sfx", "whoosh") for i in range(self.turns)]


@dataclass(frozen=True)
class CardThrow(Action):
    """Charged cards spin to (to_x, to_y) and blow up in pink. duds = how many of the LAST cards do not
    explode (one that sticks to a forehead, one that gets caught)."""
    to_x: float = 8.0
    to_y: float = -1.2
    count: int = 3
    gap: float = 0.2
    flight: float = 0.4
    duds: int = 0
    dur: float = 1.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "dur", (self.count - 1) * self.gap + self.flight)

    @property
    def hits(self) -> tuple[float, ...]:
        return tuple(self.start + i * self.gap + self.flight for i in range(self.count))

    @property
    def hit(self) -> float:
        return self.hits[0]

    def during(self, st: State, lt: float) -> State:
        i = int(lt / self.gap)
        flick = i < self.count and lt - i * self.gap < self.gap * 0.6
        return st.posed(show_back_hand=True, hand_back=(1.55, -0.5) if flick else (1.0, -0.35), expr="gian")

    def events(self, st: State) -> list[Event]:
        x0 = st.x + 1.0 * st.facing * st.scale
        out = [Event(self.start, "fx", "cards_fly", x0, st.y - 1.1 * st.scale, dur=self.dur,
                     params=(("tx", self.to_x), ("ty", self.to_y), ("gap", self.gap), ("flight", self.flight),
                             ("count", self.count)))]
        for i, t in enumerate(self.hits):
            out.append(Event(t - self.flight, "sfx", "thwip"))
            if i < self.count - self.duds:
                out += [Event(t, "fx", "card_boom", self.to_x, self.to_y, dur=0.4), Event(t, "sfx", "smash"),
                        Event(t, "shake", "hit", params=(("amp", 0.12),), dur=0.2)]
        return out


@register_fx("cards_fly", "front")
def _cards_fly(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    tx, ty, gap, flight = (float(e.param(k)) for k in ("tx", "ty", "gap", "flight"))
    out = ""
    for i in range(int(e.param("count", 3))):
        u = (t - e.t - i * gap) / flight
        if 0 <= u < 1:
            x = e.x + (tx - e.x) * u
            y = e.y + (ty - e.y) * u - 0.45 * math.sin(math.pi * u) * (1 - i * 0.6)
            trail = path(f"M {n(x)} {n(y)} L {n(x - (tx - e.x) * 0.18)} {n(y)}", stroke=KINETIC, sw=0.12,
                         extra='opacity="0.4"')
            out += trail + group(card_svg(), f"translate({n(x)} {n(y)}) rotate({n(on_twos(t) * 1300)})")
    return out


@register_fx("card_boom", "impact")
def _card_boom(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    """Pink spiky burst that pops, then thins into sparks. params: size."""
    u = on_twos(t - e.t) / e.dur
    size = float(e.param("size", 1.0))
    r = size * (0.35 + 0.75 * ease_out(min(1.0, u * 2)))
    op = n(max(0.0, 1 - u ** 2))
    turn = 0.5 * (int(u * 6) % 2)
    burst = (path(poly(star_points(0, 0, r, r * 0.6, 9, turn)), fill=KINETIC)
             + path(poly(star_points(0, 0, r * 0.62, r * 0.36, 9, turn)), fill="#ffe3f3", stroke=None))
    sparks = "".join(circle(math.cos(a) * r * 1.35, math.sin(a) * r * 1.35, 0.05 * size, KINETIC, sw=0.02)
                     for a in (i * math.tau / 7 + 0.3 for i in range(7)))
    return group(burst + sparks, f"translate({n(e.x)} {n(e.y)})", f'opacity="{op}"')


CHIEU_MARVEL3: dict[str, tuple[str, ...]] = {
    "shang_chi": ("Flurry", "RingOrbit + RingBarrage"),
    "gambit": ("StaffSpin", "CardThrow", "Look gambit_with_rings(n): vòng xỏ trên gậy"),
}

__all__ = ["Flurry", "RingOrbit", "RingBarrage", "StaffSpin", "CardThrow", "CHIEU_MARVEL3"]
