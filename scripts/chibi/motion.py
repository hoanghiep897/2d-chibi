"""Motion library. Timings are borrowed from Adobe Animate motion presets at 24 fps
and adapted to characters with no arms and no legs (references/hoat-anh.md).

Every action is a frozen dataclass with:
    during(state, lt) -> state   while the action runs (lt = seconds since start)
    commit(state)     -> state   what stays true after it ends (position, facing, expr)
    events(state)     -> [Event] effects and sounds, timed in absolute seconds

Actor.state_at() folds actions in order, so a move ALWAYS starts where the last one
ended. Never set absolute positions inside a beat, except in PoofIn (teleport).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field, replace

from . import style as S
from .character import Pose

TWOS = 2 / S.FPS  # Animate "on twos": a drawing is held for 2 frames


def on_twos(lt: float) -> float:
    return math.floor(lt / TWOS) * TWOS


def held_u(lt: float, dur: float) -> float:
    """Progress 0..1 on twos, where the LAST held drawing is the end pose.
    Plain on_twos(lt) / dur never reaches 1 before the action ends, so a jump
    would still hang in the air on its last frame and then snap down (so-loi.md #3b)."""
    return min(on_twos(lt) / max(dur - TWOS, TWOS), 1.0)


def ease_in_out(u: float) -> float:
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def ease_out(u: float) -> float:
    return 1 - (1 - u) ** 3


@dataclass(frozen=True)
class State:
    x: float
    y: float = 0.0
    rot: float = 0.0          # world degrees, positive = clockwise
    sx: float = 1.0
    sy: float = 1.0
    facing: int = 1           # +1 faces right, -1 faces left
    visible: bool = True
    scale: float = 1.0       # the look's scale, set by the Actor
    alpha: float = 1.0       # fade (dissolve, portals); 0 = fully gone
    pose: Pose = field(default_factory=Pose)

    def with_(self, **kw: object) -> "State":
        return replace(self, **kw)

    def posed(self, **kw: object) -> "State":
        return replace(self, pose=self.pose.with_(**kw))


@dataclass(frozen=True)
class Event:
    t: float
    kind: str                 # fx | sfx | shake | flash
    name: str
    x: float = 0.0
    y: float = 0.0
    dur: float = 0.5
    params: tuple = ()
    follow: bool = False      # fx that rides on the actor (speed lines, bubbles)

    def param(self, key: str, default: object = None) -> object:
        return dict(self.params).get(key, default)


@dataclass(frozen=True)
class Action:
    start: float
    dur: float = 0.0
    teleport = False

    @property
    def end(self) -> float:
        return self.start + self.dur

    def during(self, st: State, lt: float) -> State:
        return st

    def commit(self, st: State) -> State:
        return st

    def events(self, st: State) -> list[Event]:
        return []


def hand_world(st: State, dx: float = 0.0, dy: float = 0.0) -> tuple[float, float]:
    hx = (S.HAND_FRONT[0] + st.pose.hand_front[0] + dx) * st.scale * st.facing
    hy = (S.HAND_FRONT[1] + st.pose.hand_front[1] + dy) * st.scale
    return st.x + hx, st.y + hy


# ── Persistent state changes ────────────────────────────────────────────────


@dataclass(frozen=True)
class Expr(Action):
    expr: str = "binh_thuong"

    def commit(self, st: State) -> State:
        return st.posed(expr=self.expr)


@dataclass(frozen=True)
class Turn(Action):
    dur: float = TWOS

    def during(self, st: State, lt: float) -> State:
        return st.with_(sx=0.82)

    def commit(self, st: State) -> State:
        return st.with_(facing=-st.facing)


@dataclass(frozen=True)
class Appear(Action):
    """Cut in (no smoke). For showcase reels and off-screen entrances."""

    def commit(self, st: State) -> State:
        return st.with_(visible=True, alpha=1.0)


@dataclass(frozen=True)
class Vanish(Action):
    """Cut out (no smoke)."""

    def commit(self, st: State) -> State:
        return st.with_(visible=False)


@dataclass(frozen=True)
class Hold(Action):
    """Keep a pose for a while (raise prop, show back hand, light up...)."""
    pose: tuple = ()

    def during(self, st: State, lt: float) -> State:
        return st.posed(**dict(self.pose))


# ── Moves (committed) ───────────────────────────────────────────────────────

WALK_CYCLE = 20 / S.FPS   # 20 frames per cycle, body dips twice per cycle


@dataclass(frozen=True)
class Walk(Action):
    dx: float = 2.0

    def during(self, st: State, lt: float) -> State:
        q = on_twos(lt)
        ph = q / WALK_CYCLE * math.tau
        sign = 1 if self.dx >= 0 else -1
        sway = math.sin(ph)
        return st.with_(x=st.x + self.dx * held_u(lt, self.dur),
                        y=st.y - 0.05 * abs(math.sin(ph)), rot=st.rot + 4 * sign
                        ).posed(hand_front=(0.0, 0.04 * sway), hand_back=(0.0, -0.04 * sway),
                                prop_rot=6 * sway)

    def commit(self, st: State) -> State:
        return st.with_(x=st.x + self.dx)


@dataclass(frozen=True)
class Dash(Action):
    dx: float = 3.0
    dur: float = 0.35

    def during(self, st: State, lt: float) -> State:
        u = ease_in_out(min(lt / self.dur, 1.0))
        sign = 1 if self.dx >= 0 else -1
        return st.with_(x=st.x + self.dx * u, rot=st.rot + 14 * sign).posed(hand_front=(-0.1, 0.05))

    def commit(self, st: State) -> State:
        return st.with_(x=st.x + self.dx)

    def events(self, st: State) -> list[Event]:
        sign = 1 if self.dx >= 0 else -1
        return [Event(self.start, "sfx", "whoosh"),
                Event(self.start, "fx", "speed_lines", dur=self.dur, params=(("dir", sign),), follow=True),
                Event(self.start, "fx", "ghosts", dur=self.dur, follow=True)]


@dataclass(frozen=True)
class Knockback(Action):
    dx: float = 2.0
    dur: float = 0.6
    height: float = 0.7
    spin: float = -360.0

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        return st.with_(x=st.x + self.dx * ease_out(u), y=st.y - 4 * self.height * u * (1 - u),
                        rot=st.rot + self.spin * ease_out(u))

    def commit(self, st: State) -> State:
        return st.with_(x=st.x + self.dx)

    def events(self, st: State) -> list[Event]:
        lx = st.x + self.dx
        return [Event(self.end, "sfx", "thud"), Event(self.end, "fx", "dust", lx, 0.0),
                Event(self.end, "shake", "land", params=(("amp", 0.08),), dur=0.2)]


@dataclass(frozen=True)
class JumpFlip(Action):
    dx: float = 0.0
    dur: float = 0.9
    height: float = 2.0
    flips: int = 1
    crouch: float = 0.15      # anticipation share of the duration

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        if u < self.crouch:
            return st.with_(sy=0.86, sx=1.08)
        a = (u - self.crouch) / (1 - self.crouch)
        sign = 1 if (self.dx or st.facing) >= 0 else -1
        return st.with_(x=st.x + self.dx * a, y=st.y - 4 * self.height * a * (1 - a),
                        rot=st.rot + 360 * self.flips * sign * ease_in_out(a), sy=1.06)

    def commit(self, st: State) -> State:
        return st.with_(x=st.x + self.dx)

    def events(self, st: State) -> list[Event]:
        lx = st.x + self.dx
        return [Event(self.start + self.dur * self.crouch, "sfx", "jump"),
                Event(self.end, "sfx", "land"), Event(self.end, "fx", "dust", lx, 0.0),
                Event(self.end, "shake", "land", params=(("amp", 0.12),), dur=0.25)]


@dataclass(frozen=True)
class PoofOut(Action):
    dur: float = 0.08

    def during(self, st: State, lt: float) -> State:
        return st.with_(sx=1.2, sy=0.7)

    def commit(self, st: State) -> State:
        return st.with_(visible=False)

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "smoke", st.x, st.y - 1.0, dur=0.6), Event(self.start, "sfx", "poof")]


@dataclass(frozen=True)
class PoofIn(Action):
    """The only action allowed to jump: reappear at x (teleport)."""
    x: float = 0.0
    dur: float = 0.1
    teleport = True

    def during(self, st: State, lt: float) -> State:
        return st.with_(x=self.x, visible=False)

    def commit(self, st: State) -> State:
        return st.with_(x=self.x, visible=True)

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "smoke", self.x, st.y - 1.0, dur=0.6), Event(self.start, "sfx", "poof")]


# ── Transient moves (nothing committed) ─────────────────────────────────────


@dataclass(frozen=True)
class Shake(Action):
    """Run rẩy: 5 keys spaced 2 frames, random offset, held hard (no tween)."""
    dur: float = 0.8
    amp: float = 0.035
    seed: int = 3

    def during(self, st: State, lt: float) -> State:
        key = int(lt / TWOS) % 5
        rng = random.Random(self.seed * 31 + key)
        return st.with_(x=st.x + rng.uniform(-self.amp, self.amp), rot=st.rot + rng.uniform(-2, 2))


@dataclass(frozen=True)
class Nod(Action):
    """Gật đầu: head turns 20° around the neck, each key held 3 frames."""
    times: int = 2

    def __post_init__(self) -> None:
        object.__setattr__(self, "dur", self.times * 6 / S.FPS)

    def during(self, st: State, lt: float) -> State:
        f = int(lt * S.FPS) % 6
        return st.posed(head_rot=20.0 if f < 3 else 0.0, head_dy=0.03 if f < 3 else 0.0)


@dataclass(frozen=True)
class HeadShake(Action):
    """Lắc đầu: ±10°, each key held 3 frames."""
    times: int = 2

    def __post_init__(self) -> None:
        object.__setattr__(self, "dur", self.times * 6 / S.FPS)

    def during(self, st: State, lt: float) -> State:
        left = int(lt * S.FPS) % 6 < 3
        return st.posed(head_rot=-10.0 if left else 10.0, head_dx=-0.04 if left else 0.04)


@dataclass(frozen=True)
class Startle(Action):
    """Giật mình: hop up 3 frames, half-way 3 frames, land; '!' pops over the head."""
    dur: float = 0.35

    def during(self, st: State, lt: float) -> State:
        f = int(lt * S.FPS)
        y, sy = (-0.25, 1.12) if f < 3 else (-0.1, 1.04) if f < 6 else (0.0, 0.94)
        return st.with_(y=st.y + y, sy=sy).posed(expr="ngac_nhien")

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "exclaim", dur=0.5, follow=True), Event(self.start, "sfx", "startle")]


@dataclass(frozen=True)
class Punch(Action):
    """Floating hand shoots forward at face height. Hand stays above the impact star."""
    dur: float = 0.3
    dist: float = 0.55
    word: str = "BỐP!"

    def _hand(self, u: float) -> tuple[float, float]:
        if u < 0.15:
            return -0.12, 0.0
        if u < 0.35:
            k = (u - 0.15) / 0.2
            return -0.12 + (self.dist + 0.12) * k, -0.85 * k
        if u < 0.6:
            return self.dist, -0.85
        k = (u - 0.6) / 0.4
        return self.dist * (1 - k), -0.85 * (1 - k)

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        return st.with_(rot=st.rot + 6 * st.facing * (0.35 <= u < 0.6)).posed(hand_front=self._hand(u))

    def events(self, st: State) -> list[Event]:
        t = self.start + self.dur * 0.35
        hx, hy = hand_world(st, self.dist + 0.12, -0.85)
        return [Event(t, "fx", "star", hx, hy, dur=0.18),
                Event(t, "fx", "word", hx + 0.2 * st.facing, hy - 0.7, dur=0.5, params=(("word", self.word),)),
                Event(t, "sfx", "punch"), Event(t, "shake", "hit", params=(("amp", 0.1),), dur=0.18)]


@dataclass(frozen=True)
class Swing(Action):
    """Weapon swing: wind back over the head, smash forward. Prop stays above the hand."""
    dur: float = 0.5
    word: str = "RẦM!"
    reach: float = 0.9        # how far ahead the weapon head lands (D)

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        if u < 0.4:
            k = u / 0.4
            return st.posed(hand_front=(-0.15 * k, -0.45 * k), prop_rot=-110 * k)
        if u < 0.55:
            k = (u - 0.4) / 0.15
            return st.posed(hand_front=(-0.15 + 0.45 * k, -0.45 + 0.35 * k), prop_rot=-110 + 200 * k)
        return st.posed(hand_front=(0.3, -0.1), prop_rot=90)

    def events(self, st: State) -> list[Event]:
        t = self.start + self.dur * 0.55
        hx, hy = hand_world(st, self.reach, -0.1)
        return [Event(t, "fx", "star", hx, hy, dur=0.2, params=(("size", 0.7),)),
                Event(t, "fx", "word", hx, hy - 0.9, dur=0.55, params=(("word", self.word),)),
                Event(t, "sfx", "smash"), Event(t, "shake", "hit", params=(("amp", 0.16),), dur=0.25),
                Event(t, "flash", "hit", dur=0.08, params=(("amp", 0.4),))]


@dataclass(frozen=True)
class Summon(Action):
    """Raise the prop to the sky; lightning strikes it; the prop glows."""
    dur: float = 0.9

    def during(self, st: State, lt: float) -> State:
        u = min(lt / self.dur, 1.0)
        glow = 0.0 if u < 0.25 else min(1.0, (u - 0.25) * 4) * (1 - max(0.0, u - 0.8) * 5)
        return st.posed(hand_front=(-0.02, -0.9), prop_rot=0, glow=glow, expr="gian")

    def events(self, st: State) -> list[Event]:
        t = self.start + self.dur * 0.25
        hx, hy = hand_world(st, -0.02, -0.9 - 0.45)
        return [Event(t, "fx", "lightning", hx, hy, dur=0.3),
                Event(t, "flash", "bolt", dur=0.1, params=(("amp", 0.5),)),
                Event(t, "sfx", "thunder"), Event(t, "shake", "bolt", params=(("amp", 0.1),), dur=0.3)]


@dataclass(frozen=True)
class Say(Action):
    words: str = ""
    dur: float = 1.2

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "bubble", dur=self.dur, params=(("words", self.words),), follow=True),
                Event(self.start, "sfx", "pop")]
