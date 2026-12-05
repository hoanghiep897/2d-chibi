"""Moves between two characters, and entrances, for short films.

    spidey.do(SwingIn(9.0, dx=-3.0), Dash(10.0, dx=-0.9), Hug(10.4, dur=4.0))
    doom.do(Brace(10.4, dur=4.0, front_hand=False))   # stands stiff while being hugged
    spidey.do(Puzzle(20.0))                 # "?" over the head
    loki.do(Shapeshift(3.0, into=loki_disguise(CAPTAIN)))   # green shimmer, now he is "Cap"

Same contract as motion.py: frozen dataclasses, (start, dur, ...) positional, everything
else by keyword. Imported by scene.py, so the "question" and "swing_web" effects are
always registered (and "shimmer").
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from . import fx_chieu as F
from . import style as S
from .fx_registry import register_fx
from .character import Look
from .motion import Action, Event, State, ease_in_out, hand_world, held_u, on_twos
from .svg import circle, ellipse, group, n, path

QUESTION_BLUE = "#3f7fd6"
SQUEEZE = 0.25        # seconds per squeeze of a hug
SHIFT_GREEN = "#4fd36b"
SHIFT_GOLD = "#f2c230"


@dataclass(frozen=True)
class Hug(Action):
    """Arms round whoever stands in front (walk or Dash up to them first), eyes
    closed, a little squeeze every quarter second. The front hand is drawn over the
    other character's body, so the arm reads as wrapped round them."""
    dur: float = 2.0
    lean: float = 8.0

    def during(self, st: State, lt: float) -> State:
        squeeze = int(on_twos(lt) / SQUEEZE) % 2
        out = st.posed(expr="vui", hand_front=(0.42, -0.30), hand_back=(0.30, -0.36), show_back_hand=True,
                       show_prop=False, head_rot=st.facing * self.lean)
        return out.with_(sx=1.0 + 0.04 * squeeze, sy=1.0 - 0.03 * squeeze, rot=st.facing * 4)

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "sfx", "pop")]


@dataclass(frozen=True)
class Brace(Action):
    """Frozen stiff with both arms held out from the body (being hugged, an awkward moment).
    front_hand=False while someone hugs from the front: that arm is behind them, and
    drawn it would sit on the hugger's face (hands are drawn above every body)."""
    dur: float = 2.0
    expr: str = "ngac_nhien"
    front_hand: bool = True

    def during(self, st: State, lt: float) -> State:
        return st.posed(expr=self.expr, hand_front=(0.28, -0.62), hand_back=(-0.30, -0.62),
                        show_back_hand=True, show_front_hand=self.front_hand, show_prop=False)


@dataclass(frozen=True)
class SwingIn(Action):
    """Swing in on a web line from off screen (dx < 0 comes from the left), let go and land.

    The line hangs from an anchor high above; the body swings down through the arc,
    lets go at 70% and drops onto the spot. Whole frames on twos: keep dur a multiple
    of 1/12 s (so-loi.md #16)."""
    dx: float = -3.0      # only its sign is used: < 0 enters from the left, > 0 from the right
    rope: float = 5.0
    dur: float = 0.75
    teleport = True

    def _arc(self, st: State) -> tuple[float, float, float, float]:
        """(anchor x, anchor y, start angle, end angle) in a frame where + swings toward the landing."""
        f = 1 if self.dx < 0 else -1          # direction of travel
        a0, a1 = -math.radians(70), math.radians(18)
        # anchor behind the landing spot, so the body lets go just short of it and keeps going forward
        ax = st.x - f * (self.rope * math.sin(a1) + 0.3)
        ay = -self.rope - 0.4
        return ax, ay, a0, a1

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        f = 1 if self.dx < 0 else -1
        ax, ay, a0, a1 = self._arc(st)
        hold = st.posed(hand_front=(0.05, -0.95), expr="vui").with_(visible=True, facing=f)
        if u < 0.7:
            k = ease_in_out(u / 0.7)
            a = a0 + (a1 - a0) * k
            x, y = ax + f * self.rope * math.sin(a), ay + self.rope * math.cos(a)
            return hold.with_(x=x, y=y, rot=f * math.degrees(a) * 0.5)
        k = (u - 0.7) / 0.3
        rx, ry = ax + f * self.rope * math.sin(a1), ay + self.rope * math.cos(a1)
        land = st.with_(visible=True, facing=f)
        if k < 0.66:
            q = k / 0.66
            return land.with_(x=rx + (st.x - rx) * q, y=ry * (1 - q * q), rot=f * 6)
        return land.with_(sy=0.86, sx=1.08)

    def commit(self, st: State) -> State:
        return st.with_(visible=True, facing=1 if self.dx < 0 else -1)

    def events(self, st: State) -> list[Event]:
        ax, ay, _, _ = self._arc(st)
        release = self.start + self.dur * 0.7
        land = self.start + self.dur * (0.7 + 0.3 * 0.66)
        return [Event(self.start, "sfx", "thwip"), Event(self.start + 0.2, "sfx", "whoosh"),
                Event(self.start, "fx", "swing_web", dur=release - self.start, params=(("ax", ax), ("ay", ay))),
                Event(land, "sfx", "land"), Event(land, "fx", "dust", st.x, 0.0, dur=0.5),
                Event(land, "shake", "land", params=(("amp", 0.06),), dur=0.2)]


@register_fx("swing_web", "front")
def _swing_web(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    st = actor.state_at(t)
    hx, hy = hand_world(st, 0.05, -0.95)
    return F.web_line(hx, hy, float(e.param("ax")), float(e.param("ay")), 1.0)


@dataclass(frozen=True)
class Puzzle(Action):
    """A blue "?" pops over the head (confused, looking from one to the other)."""
    life: float = 0.7

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "question", dur=self.life, follow=True)]


def question(x: float, y: float, lt: float, life: float) -> str:
    if lt < 0 or lt > life:
        return ""
    s = min(1.0, lt / 0.06) * (1.15 - 0.15 * min(1.0, lt / 0.12))
    hook = "M -0.12 -0.40 Q -0.12 -0.56 0.02 -0.56 Q 0.17 -0.56 0.17 -0.42 Q 0.17 -0.31 0.04 -0.26 L 0.03 -0.15"
    mark = (path(hook, stroke=S.INK, sw=0.13) + path(hook, stroke=QUESTION_BLUE, sw=0.07)
            + circle(0.03, -0.02, 0.055, QUESTION_BLUE, sw=0.035))
    return group(mark, f"translate({n(x)} {n(y)}) scale({n(s)})")


@register_fx("question", "text")
def _question(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    st = actor.state_at(t)
    k = st.scale
    return question(st.x + 0.45 * st.facing * k, st.y - 2.25 * k, t - e.t, e.dur)


@dataclass(frozen=True)
class Shapeshift(Action):
    """Turn into another Look in a green shimmer (Loki). The body squeezes thin, the new look
    takes over half way, then it springs back. To change back, shift into the actor's own look."""
    into: Look | None = None
    dur: float = 0.5

    def __post_init__(self) -> None:
        if self.into is None:
            raise ValueError("Shapeshift cần into=<Look> (muốn trở lại thì truyền look gốc)")

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        q = 1 - abs(2 * u - 1)                    # 0 → 1 at the swap → 0
        out = st if u < 0.5 else st.with_(look=self.into, scale=self.into.scale)
        return out.with_(sx=1 - 0.45 * q, sy=1 + 0.12 * q)

    def commit(self, st: State) -> State:
        return st.with_(look=self.into, scale=self.into.scale)

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "shimmer", dur=self.dur + 0.35, follow=True),
                Event(self.start, "sfx", "magic")]


def _sparkle(x: float, y: float, s: float, fill: str) -> str:
    d = (f"M {n(x)} {n(y - s)} L {n(x + s * .25)} {n(y - s * .25)} L {n(x + s)} {n(y)} "
         f"L {n(x + s * .25)} {n(y + s * .25)} L {n(x)} {n(y + s)} L {n(x - s * .25)} {n(y + s * .25)} "
         f"L {n(x - s)} {n(y)} L {n(x - s * .25)} {n(y - s * .25)} Z")
    return path(d, fill=fill, sw=0.025)


def shimmer(x: float, cy: float, k: float, lt: float, life: float) -> str:
    """Green swirl round the body with sparkles flying out; fades over `life`."""
    if lt < 0 or lt > life:
        return ""
    lt = on_twos(lt)
    u = lt / life
    fade = 1 - max(0.0, (u - 0.6) / 0.4)
    rings = "".join(
        group(ellipse(0, 0, (0.75 + 0.15 * i) * k, (1.25 + 0.1 * i) * k, "none", stroke=SHIFT_GREEN, sw=0.07,
                      extra=f'stroke-dasharray="{n(0.5 * k)} {n(0.35 * k)}"'),
              f"translate({n(x)} {n(cy)}) rotate({n(lt * 900 * (1 if i else -1))})")
        for i in range(2))
    sparks = ""
    for i in range(7):
        a = i * 2 * math.pi / 7 + lt * 4
        r = (0.5 + 1.1 * u) * k
        sparks += _sparkle(x + r * math.cos(a) * 0.8, cy + r * math.sin(a) * 1.2,
                           0.13 * k * (1 - 0.5 * u), SHIFT_GOLD if i % 2 else SHIFT_GREEN)
    return f'<g opacity="{n(0.9 * fade)}">{rings}{sparks}</g>'


@register_fx("shimmer", "impact")
def _shimmer(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    st = actor.state_at(t)
    return shimmer(st.x, st.y - 1.1 * st.scale, st.scale, t - e.t, e.dur)


__all__ = ["Hug", "Brace", "SwingIn", "Puzzle", "Shapeshift", "question", "shimmer"]
