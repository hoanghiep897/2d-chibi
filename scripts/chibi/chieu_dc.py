"""DC signature moves. Same contract as chieu.py: each move has `.hit`, draws only
the caster and the effect, and the target's reaction is scripted on the target.

Imported at the bottom of chieu.py, so `from chibi.chieu import ...` sees these too.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import fx_chieu as F
from . import style as S
from .cast.dc import batarang_svg
from .chieu import TARGET_Y, _hit_events, _p, _Throw, _throw_drawer
from .fx_registry import register_fx
from .motion import Action, Event, State, ease_in_out, ease_out, hand_world, held_u

# ── Superman ────────────────────────────────────────────────────────────────


def _eye_world(st: State, side: int) -> tuple[float, float]:
    """World position of one eye (side -1 = back eye, +1 = front eye)."""
    ex = (S.FACE_SHIFT + side * S.EYE_DX) * st.scale * st.facing
    return st.x + ex, st.y + (S.HEAD_CY + S.EYE_Y) * st.scale


@dataclass(frozen=True)
class HeatVision(Action):
    """Two red beams from the eyes."""
    to_x: float = 8.0
    to_y: float = TARGET_Y
    dur: float = 1.0

    @property
    def hit(self) -> float:
        return self.start + 0.3

    def during(self, st: State, lt: float) -> State:
        return st.posed(expr="gian")

    def events(self, st: State) -> list[Event]:
        out = [Event(self.start, "sfx", "charge"), Event(self.hit, "sfx", "heat")]
        for side, dy in ((-1, -0.06), (1, 0.06)):
            ex, ey = _eye_world(st, side)
            par = (("hx", ex), ("hy", ey), ("tx", self.to_x), ("ty", self.to_y + dy))
            out.append(Event(self.hit, "fx", "heat_beam", dur=self.dur - 0.3, params=par))
        return out + _hit_events(self.hit, self.to_x, self.to_y, "XÈO!", "smash", shake=0.08, size=0.45)


@register_fx("heat_beam", "impact")
def _heat_beam(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    u = (t - e.t) / e.dur
    grow = min(1.0, (t - e.t) / 0.06)
    hx, hy, tx, ty = _p(e, "hx"), _p(e, "hy"), _p(e, "tx"), _p(e, "ty")
    width = 0.07 * (1 - max(0.0, u - 0.7) / 0.3) * (0.85 + 0.15 * (int(t * S.FPS) % 2))
    return F.beam(hx, hy, hx + (tx - hx) * grow, hy + (ty - hy) * grow, width, F.HEAT)


@dataclass(frozen=True)
class FlyingPunch(Action):
    """Lift off, fly flat at the target fist first, land past where it was."""
    dx: float = 3.0
    height: float = 0.7
    dur: float = 1.25  # whole frames on twos, so the last drawing is on the ground

    @property
    def hit(self) -> float:
        return self.start + self.dur * 0.55

    def during(self, st: State, lt: float) -> State:
        u, f = held_u(lt, self.dur), st.facing
        fist = st.posed(hand_front=(0.3, -0.35), expr="gian")
        if u < 0.2:
            return fist.with_(y=st.y - self.height * ease_out(u / 0.2))
        if u < 0.55:
            k = ease_in_out((u - 0.2) / 0.35)
            return fist.with_(x=st.x + f * self.dx * k, y=st.y - self.height, rot=f * 12)
        k = ease_in_out((u - 0.55) / 0.45)
        return st.with_(x=st.x + f * self.dx, y=st.y - self.height * (1 - k))

    def commit(self, st: State) -> State:
        return st.with_(x=st.x + st.facing * self.dx)

    def events(self, st: State) -> list[Event]:
        f = st.facing
        hx = st.x + f * (self.dx + 0.9 * st.scale)
        hy = st.y - self.height - 1.0 * st.scale
        return [Event(self.start, "sfx", "jump"), Event(self.start + self.dur * 0.2, "sfx", "whoosh"),
                Event(self.start + self.dur * 0.2, "fx", "speed_lines", dur=self.dur * 0.35,
                      params=(("dir", f),)),
                Event(self.start + self.dur * 0.2, "fx", "ghosts", dur=self.dur * 0.35),
                *_hit_events(self.hit, hx, hy, "BỐP!", "smash", shake=0.16)]


# ── Batman ──────────────────────────────────────────────────────────────────

register_fx("batarang_fly", "front")(_throw_drawer(batarang_svg, 0.6))


@dataclass(frozen=True)
class BatarangThrow(_Throw):
    """The batarang spins to the target and curves back to the glove."""
    dur: float = 1.0
    word: str = "CHÁT!"
    sound: str = "punch"
    fx_name: str = "batarang_fly"


# ── Wonder Woman ────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class LassoBind(Action):
    """The Lasso of Truth flies out and ties round the target, glowing."""
    to_x: float = 8.0
    to_y: float = TARGET_Y
    dur: float = 1.8
    width: float = 0.55
    word: str = "VÚT!"     # "" for no word (e.g. an English film: "WHIP!")

    @property
    def hit(self) -> float:
        return self.start + 0.25

    def during(self, st: State, lt: float) -> State:
        return st.posed(hand_front=(0.3, -0.35), show_prop=False, expr="gian", glow=1.0)

    def events(self, st: State) -> list[Event]:
        hx, hy = hand_world(st, 0.3, -0.35)
        edge = self.to_x - (1 if self.to_x > hx else -1) * self.width
        par = (("hx", hx), ("hy", hy), ("tx", edge), ("ty", self.to_y))
        out = [Event(self.start, "sfx", "whip"), Event(self.hit, "sfx", "magic"),
               Event(self.start, "fx", "lasso_rope", dur=self.dur, params=par),
               Event(self.hit, "fx", "lasso_loop", self.to_x, self.to_y, dur=self.dur - 0.25,
                     params=(("w", self.width),))]
        if self.word:
            out.append(Event(self.hit, "fx", "word", self.to_x, self.to_y - 1.2, dur=0.6,
                             params=(("word", self.word),)))
        return out


@register_fx("lasso_rope", "front")
def _lasso_rope(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    lt = t - e.t
    u = min(1.0, lt / 0.25)
    sag = 0.25 if u < 1 else 0.06  # taut once it has caught
    return F.lasso_rope(_p(e, "hx"), _p(e, "hy"), _p(e, "tx"), _p(e, "ty"), u, sag)


@register_fx("lasso_loop", "front")
def _lasso_loop(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    grow = min(1.0, (t - e.t) / 0.08)
    return F.lasso_loop(e.x, e.y, _p(e, "w", 0.55) * (1.4 - 0.4 * grow), t - e.t)


@dataclass(frozen=True)
class BraceletBlock(Action):
    """Fist up in front of the face; a blast rings off the bracelet."""
    dur: float = 0.9

    @property
    def hit(self) -> float:
        return self.start + 0.15

    def during(self, st: State, lt: float) -> State:
        return st.posed(hand_front=(-0.1, -0.6), show_prop=False, expr="gian")

    def events(self, st: State) -> list[Event]:
        hx, hy = hand_world(st, -0.1, -0.6)
        return [Event(self.hit, "fx", "bracelet_burst", hx + 0.1 * st.facing, hy, dur=0.4),
                Event(self.hit, "sfx", "clang"),
                Event(self.hit, "shake", "block", params=(("amp", 0.1),), dur=0.25),
                Event(self.hit, "flash", "block", dur=0.08, params=(("amp", 0.25),)),
                Event(self.hit, "fx", "word", hx, hy - 0.7, dur=0.55, params=(("word", "CHOANG!"),))]


@register_fx("bracelet_burst", "impact")
def _bracelet_burst(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    return F.bracelet_burst(e.x, e.y, t - e.t, e.dur)


CHIEU_DC: dict[str, tuple[str, ...]] = {
    "superman": ("HeatVision", "FlyingPunch"),
    "batman": ("BatarangThrow", "PoofOut/PoofIn"),
    "wonder_woman": ("LassoBind", "BraceletBlock"),
}

__all__ = ["HeatVision", "FlyingPunch", "BatarangThrow", "LassoBind", "BraceletBlock", "CHIEU_DC"]
