"""Signature moves (chiêu đặc trưng), one set per character, each with its own
effects and sound. Every move has `.hit`: the absolute time it lands, so the
target's reaction can be timed to the frame:

    blast = RepulsorBlast(6.0, to_x=8.5)
    tony.do(blast)
    loki.do(Knockback(blast.hit, dx=1.5))

Moves only draw the caster and the effect. What happens to the target is
scripted on the target (Knockback, Shake, Dissolve...).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from . import fx_chieu as F
from . import style as S
from .cast.marvel import mjolnir_svg, shield_svg
from .fx_registry import register_fx
from .motion import Action, Event, State, ease_in_out, ease_out, hand_world, held_u
from .svg import ellipse, group, n

TARGET_Y = -1.0   # aim at the middle of the target's body


def _p(e: Event, key: str, default: float = 0.0) -> float:
    return float(e.param(key, default))


def _hit_events(t: float, x: float, y: float, word: str, sound: str, shake: float = 0.12,
                size: float = 0.55) -> list[Event]:
    out = [Event(t, "fx", "star", x, y, dur=0.2, params=(("size", size),)),
           Event(t, "sfx", sound), Event(t, "shake", "hit", params=(("amp", shake),), dur=0.25)]
    if word:
        out.append(Event(t, "fx", "word", x, y - 0.8, dur=0.55, params=(("word", word),)))
    return out


# ── Thrown weapons: Thor's hammer, Cap's shield ─────────────────────────────


def _thrown_pos(u: float, start: tuple[float, float], target: tuple[float, float],
                back: tuple[float, float]) -> tuple[float, float] | None:
    """Out 10–35%, stuck 35–45%, back 45–80%; None while it is in the hand."""
    if u < 0.10 or u >= 0.80:
        return None
    if u < 0.35:
        k = ease_in_out((u - 0.10) / 0.25)
        a, b, lift = start, target, -0.5
    elif u < 0.45:
        return target
    else:
        k = ease_in_out((u - 0.45) / 0.35)
        a, b, lift = target, back, -0.7
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + lift * math.sin(math.pi * k)


@dataclass(frozen=True)
class _Throw(Action):
    to_x: float = 8.0
    to_y: float = TARGET_Y
    dur: float = 1.1
    word: str = ""
    sound: str = "smash"
    fx_name: str = ""

    @property
    def hit(self) -> float:
        return self.start + self.dur * 0.35

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        in_hand = u < 0.10 or u >= 0.80
        reach = (0.25, -0.35) if (u < 0.12 or 0.74 < u < 0.86) else (0.0, 0.0)
        return st.posed(show_prop=in_hand, hand_front=reach)

    def events(self, st: State) -> list[Event]:
        hx, hy = hand_world(st, 0.25, -0.35)
        par = (("hx", hx), ("hy", hy), ("tx", self.to_x), ("ty", self.to_y))
        return [Event(self.start, "fx", self.fx_name, dur=self.dur, params=par, follow=True),
                Event(self.start + self.dur * 0.1, "sfx", "whoosh"),
                Event(self.start + self.dur * 0.45, "sfx", "whoosh"),
                *_hit_events(self.hit, self.to_x, self.to_y, self.word, self.sound)]


def _throw_drawer(draw_obj, spin_y: float):  # noqa: ANN001, ANN202
    def drawer(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
        st = actor.state_at(t)
        back = hand_world(st.with_(pose=st.pose.with_(hand_front=(0.0, 0.0))), 0.25, -0.35)
        pos = _thrown_pos((t - e.t) / e.dur, (_p(e, "hx"), _p(e, "hy")), (_p(e, "tx"), _p(e, "ty")), back)
        if pos is None:
            return ""
        spin = (t - e.t) * 1100
        k = actor.look.scale
        return group(draw_obj(), f"translate({n(pos[0])} {n(pos[1])}) scale({n(k)} {n(k * spin_y)}) "
                                 f"rotate({n(spin)})")
    return drawer


register_fx("hammer_fly", "front")(_throw_drawer(lambda: group(mjolnir_svg(), "translate(0 0.2)"), 1.0))
register_fx("shield_fly", "front")(_throw_drawer(shield_svg, 0.45))


@dataclass(frozen=True)
class HammerThrow(_Throw):
    """Thor: Mjölnir spins to the target and comes back to his hand."""
    word: str = "RẦM!"
    sound: str = "smash"
    fx_name: str = "hammer_fly"


@dataclass(frozen=True)
class ShieldThrow(_Throw):
    """Captain America: the shield flies flat, rings off the target, comes back."""
    word: str = "KENG!"
    sound: str = "clang"
    fx_name: str = "shield_fly"


@dataclass(frozen=True)
class HammerRecall(Action):
    """Thor holds out his hand and Mjölnir flies to it from (from_x, from_y): off a table,
    out of a room, through a door. The hand is empty until it lands (`caught`).
    `arc` lifts the middle of the flight (raise it to clear heads in between)."""
    from_x: float = 0.0
    from_y: float = -0.9
    flight: float = 0.5
    dur: float = 1.0
    arc: float = 0.4

    @property
    def caught(self) -> float:
        return self.start + self.flight

    def during(self, st: State, lt: float) -> State:
        return st.posed(hand_front=(0.1, -0.45), show_prop=lt >= self.flight)

    def events(self, st: State) -> list[Event]:
        par = (("fx", self.from_x), ("fy", self.from_y), ("flight", self.flight), ("arc", self.arc))
        return [Event(self.start, "fx", "hammer_recall", dur=self.flight, params=par, follow=True),
                Event(self.start, "sfx", "whoosh"), Event(self.caught, "sfx", "clang"),
                Event(self.caught, "shake", "catch", params=(("amp", 0.05),), dur=0.15)]


@register_fx("hammer_recall", "front")
def _hammer_recall(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    u = (t - e.t) / _p(e, "flight", 0.5)
    if not 0 <= u < 1:
        return ""
    hx, hy = hand_world(actor.state_at(t), 0.0, -0.35)
    k = ease_in_out(u)
    x = _p(e, "fx") + (hx - _p(e, "fx")) * k
    y = _p(e, "fy") + (hy - _p(e, "fy")) * k - _p(e, "arc", 0.4) * math.sin(math.pi * k)
    s = actor.look.scale
    return group(group(mjolnir_svg(), "translate(0 0.2)"),
                 f"translate({n(x)} {n(y)}) scale({n(s)}) rotate({n((t - e.t) * 900)})")


# ── Iron Man: repulsor blast ────────────────────────────────────────────────


@dataclass(frozen=True)
class RepulsorBlast(Action):
    to_x: float = 8.0
    to_y: float = TARGET_Y
    dur: float = 0.9

    @property
    def hit(self) -> float:
        return self.start + self.dur * 0.4

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        glow = min(1.0, u / 0.4) if u < 0.8 else max(0.0, (1 - u) / 0.2)
        return st.posed(hand_front=(0.2, -0.3), glow=glow, expr="gian")

    def events(self, st: State) -> list[Event]:
        hx, hy = hand_world(st, 0.2 + 0.12, -0.3)
        par = (("hx", hx), ("hy", hy), ("tx", self.to_x), ("ty", self.to_y))
        return [Event(self.start, "sfx", "charge"),
                Event(self.hit, "fx", "beam", dur=self.dur * 0.35, params=par),
                Event(self.hit, "flash", "beam", dur=0.08, params=(("amp", 0.3),)),
                *_hit_events(self.hit, self.to_x, self.to_y, "", "laser")]


@register_fx("beam", "impact")
def _beam(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    u = (t - e.t) / e.dur
    width = 0.16 * (1 - max(0.0, u - 0.6) / 0.4) * (0.85 + 0.15 * (int(t * S.FPS) % 2))
    return F.beam(_p(e, "hx"), _p(e, "hy"), _p(e, "tx"), _p(e, "ty"), width)


# ── Spider-Man: web shot ────────────────────────────────────────────────────


@dataclass(frozen=True)
class WebShot(Action):
    to_x: float = 8.0
    to_y: float = TARGET_Y
    dur: float = 0.7

    @property
    def hit(self) -> float:
        return self.start + 0.15

    def during(self, st: State, lt: float) -> State:
        return st.posed(hand_front=(0.2, -0.4))

    def events(self, st: State) -> list[Event]:
        hx, hy = hand_world(st, 0.2, -0.4)
        par = (("hx", hx), ("hy", hy), ("tx", self.to_x), ("ty", self.to_y))
        return [Event(self.start, "sfx", "thwip"),
                Event(self.start, "fx", "web_line", dur=self.dur, params=par),
                Event(self.hit, "fx", "web_splat", self.to_x, self.to_y, dur=1.4)]


@register_fx("web_line", "front")
def _web_line(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    lt = t - e.t
    return F.web_line(_p(e, "hx"), _p(e, "hy"), _p(e, "tx"), _p(e, "ty"), min(1.0, lt / 0.15))


@register_fx("web_splat", "front")
def _web_splat(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    grow = min(1.0, (t - e.t) / 0.08)
    return F.web_splat(e.x, e.y, 0.42 * grow)


# ── Black Widow: Widow's Bite ───────────────────────────────────────────────


@dataclass(frozen=True)
class WidowBite(Action):
    """Close range: electric arcs from her wrist to the target."""
    to_x: float = 5.0
    to_y: float = TARGET_Y
    dur: float = 0.8

    @property
    def hit(self) -> float:
        return self.start + self.dur * 0.2

    def during(self, st: State, lt: float) -> State:
        return st.posed(hand_front=(0.25, -0.3), expr="gian")

    def events(self, st: State) -> list[Event]:
        hx, hy = hand_world(st, 0.25 + 0.1, -0.3)
        par = (("hx", hx), ("hy", hy), ("tx", self.to_x), ("ty", self.to_y))
        return [Event(self.hit, "fx", "arcs", dur=self.dur * 0.7, params=par),
                *_hit_events(self.hit, self.to_x, self.to_y, "ZZZT!", "zap", shake=0.06, size=0.4)]


@register_fx("arcs", "impact")
def _arcs(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    lt = t - e.t
    a = (_p(e, "hx"), _p(e, "hy"), _p(e, "tx"), _p(e, "ty"))
    return F.electric_arc(*a, lt, seed=1) + F.electric_arc(*a, lt, seed=7)


# ── Hulk: ground smash ──────────────────────────────────────────────────────


@dataclass(frozen=True)
class GroundSmash(Action):
    dur: float = 1.0

    @property
    def hit(self) -> float:
        return self.start + self.dur * 0.45

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        if u < 0.35:
            k = ease_out(u / 0.35)
            return st.with_(y=st.y - 0.6 * k).posed(hand_front=(-0.1, -0.7 * k), hand_back=(0.1, -0.7 * k),
                                                   show_back_hand=True, expr="gian")
        if u < 0.45:
            k = (u - 0.35) / 0.1
            return st.with_(y=st.y - 0.6 * (1 - k), sy=1.0 - 0.1 * k).posed(
                hand_front=(0.05, -0.7 + 1.2 * k), hand_back=(0.1, -0.7 + 1.2 * k), show_back_hand=True,
                expr="gian")
        return st.with_(sy=0.92).posed(hand_front=(0.05, 0.5), hand_back=(0.1, 0.5), show_back_hand=True,
                                       expr="gian")

    def events(self, st: State) -> list[Event]:
        return [Event(self.hit, "fx", "shockwave", st.x + 0.55 * st.facing * st.scale, dur=0.7),
                Event(self.hit, "fx", "dust", st.x, 0.0, dur=0.5),
                Event(self.hit, "fx", "word", st.x, -3.0 * st.scale, dur=0.6, params=(("word", "RẦM!!"),)),
                Event(self.hit, "sfx", "smash"), Event(self.hit, "sfx", "rumble"),
                Event(self.hit, "shake", "smash", params=(("amp", 0.28),), dur=0.6),
                Event(self.hit, "flash", "smash", dur=0.1, params=(("amp", 0.3),))]


@register_fx("shockwave", "fx_under")
def _shockwave(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    return F.shockwave(e.x, t - e.t, e.dur)


# ── Loki: illusion clones ───────────────────────────────────────────────────


@dataclass(frozen=True)
class CloneTrick(Action):
    """Two green-tinted illusions pop out beside Loki, wobble, and vanish."""
    dur: float = 1.6
    spread: float = 1.5

    @property
    def hit(self) -> float:
        return self.start

    def during(self, st: State, lt: float) -> State:
        return st.posed(expr="vui", glow=1.0)

    def events(self, st: State) -> list[Event]:
        out = [Event(self.start, "sfx", "magic"), Event(self.start, "sfx", "poof"),
               Event(self.start, "fx", "clones", dur=self.dur, params=(("spread", self.spread),), follow=True),
               Event(self.end - 0.05, "sfx", "poof")]
        for side in (-1, 1):
            cx = st.x + side * self.spread
            out += [Event(self.start, "fx", "smoke", cx, -1.0, dur=0.5),
                    Event(self.end - 0.05, "fx", "smoke", cx, -1.0, dur=0.5)]
        return out


@register_fx("clones", "main")
def _clones(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    st = actor.state_at(t)
    spread = _p(e, "spread", 1.5)
    out = ""
    for i, side in enumerate((-1, 1)):
        wob = 0.04 * math.sin((int(t * S.FPS) // 2) * 1.7 + i)
        cst = st.with_(x=st.x + side * spread + wob)
        out += ellipse(cst.x, -1.0 * st.scale, 0.75 * st.scale, 1.25 * st.scale, "#5cf08a", stroke=None,
                       extra='opacity="0.18"')
        _, main, front = scene.actor_svg(actor, cst, f"{actor.name}c{i}", t, 0.55)
        out += main + front
    return out


# ── Thanos: the snap (pair with Dissolve on the target) ─────────────────────


@dataclass(frozen=True)
class Snap(Action):
    dur: float = 1.1
    word: str = "TÁCH!"          # the sound word; "SNAP!" in English films

    @property
    def hit(self) -> float:
        return self.start + self.dur * 0.5

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        glow = min(1.0, u / 0.45)
        return st.posed(hand_front=(-0.05, -0.75), glow=glow, expr="gian" if u < 0.5 else "binh_thuong")

    def events(self, st: State) -> list[Event]:
        hx, hy = hand_world(st, -0.05, -0.75)
        return [Event(self.start, "sfx", "charge"), Event(self.hit, "sfx", "snap"),
                Event(self.hit, "flash", "snap", dur=0.15, params=(("amp", 0.7),)),
                Event(self.hit, "fx", "word", hx, hy - 0.5, dur=0.5, params=(("word", self.word),))]


@dataclass(frozen=True)
class Dissolve(Action):
    """The target crumbles into flakes and is gone (after Snap)."""
    dur: float = 1.4

    def during(self, st: State, lt: float) -> State:
        u = min(lt / self.dur, 1.0)
        return st.with_(alpha=max(0.0, 1 - u ** 0.7)).posed(expr="so")

    def commit(self, st: State) -> State:
        return st.with_(visible=False, alpha=0.0)

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "flakes", st.x, st.y, dur=self.dur + 0.4,
                      params=(("h", 2.1 * st.scale),)),
                Event(self.start, "sfx", "crumble")]


@register_fx("flakes", "fx_under")
def _flakes(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    return F.dissolve_flakes(e.x, e.y, _p(e, "h", 2.1), t - e.t, e.dur)


# ── Doctor Strange: mandala shield, portal step ─────────────────────────────


@dataclass(frozen=True)
class MagicShield(Action):
    dur: float = 1.4
    radius: float = 0.75

    @property
    def hit(self) -> float:
        return self.start + 0.15

    def during(self, st: State, lt: float) -> State:
        return st.posed(hand_front=(0.2, -0.35), glow=1.0, expr="gian")

    def events(self, st: State) -> list[Event]:
        hx, hy = hand_world(st, 0.2 + 0.35, -0.35)
        return [Event(self.start, "sfx", "magic"),
                Event(self.start, "fx", "mandala", hx, hy, dur=self.dur, params=(("r", self.radius),))]


@register_fx("mandala", "impact")
def _mandala(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    lt = t - e.t
    k = min(1.0, lt / 0.15) * min(1.0, (e.dur - lt) / 0.15)
    return F.magic_circle(e.x, e.y, _p(e, "r", 0.75) * k, lt * 90)


@dataclass(frozen=True)
class PortalStep(Action):
    """Open a sling-ring portal ahead, step in, step out of a second one at to_x."""
    to_x: float = 8.0
    dur: float = 1.6
    step: float = 0.9
    teleport = True

    @property
    def hit(self) -> float:
        return self.start + self.dur * 0.55

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        f = st.facing
        if u < 0.5:
            walk = ease_in_out(min(1.0, max(0.0, (u - 0.2) / 0.3)))
            alpha = 1.0 - min(1.0, max(0.0, (u - 0.38) / 0.12))
            return st.with_(x=st.x + f * self.step * walk, alpha=alpha).posed(hand_front=(0.15, -0.3), glow=1.0)
        walk = ease_in_out(min(1.0, (u - 0.5) / 0.3))
        alpha = min(1.0, (u - 0.5) / 0.12)
        return st.with_(x=self.to_x - f * self.step * (1 - walk), alpha=alpha).posed(glow=1.0 - walk)

    def commit(self, st: State) -> State:
        return st.with_(x=self.to_x, alpha=1.0)

    def events(self, st: State) -> list[Event]:
        f = st.facing
        a_x = st.x + f * (self.step + 0.15)
        b_x = self.to_x - f * (self.step * 0.6)
        return [Event(self.start, "sfx", "portal"), Event(self.start + self.dur * 0.45, "sfx", "portal"),
                Event(self.start, "fx", "portal", a_x, -1.15, dur=self.dur * 0.62),
                Event(self.start + self.dur * 0.38, "fx", "portal", b_x, -1.15, dur=self.dur * 0.62)]


@register_fx("portal", "shadows")
def _portal(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    lt = t - e.t
    k = min(1.0, lt / 0.2) * min(1.0, (e.dur - lt) / 0.2)
    return F.portal(e.x, e.y, _p(e, "r", 1.25) * max(k, 0.0), lt, str(e.param("inside", "#9fd3ff")),
                    str(e.param("ring", F.MAGIC)))


# ── Who knows which moves ───────────────────────────────────────────────────

CHIEU_THEO_NHAN_VAT: dict[str, tuple[str, ...]] = {
    "thor": ("Summon", "Swing", "HammerThrow", "HammerRecall"),
    "loki": ("CloneTrick", "PoofOut/PoofIn"),
    "hulk": ("GroundSmash", "JumpFlip", "Punch"),
    "iron_man": ("RepulsorBlast",),
    "captain": ("ShieldThrow", "Punch"),
    "spider_man": ("WebShot", "JumpFlip"),
    "black_widow": ("WidowBite", "JumpFlip"),
    "thanos": ("Snap", "Punch"),
    "doctor_strange": ("MagicShield", "PortalStep"),
    "iron_man_armor": ("RepulsorBlast", "DropIn/LiftOff"),
    "doctor_doom": ("Unmask", "Effect(name='arcs') tia điện", "Effect(name='portal') cổng xanh"),
}

__all__ = ["HammerThrow", "HammerRecall", "ShieldThrow", "RepulsorBlast", "WebShot", "WidowBite", "GroundSmash",
           "CloneTrick", "Snap", "Dissolve", "MagicShield", "PortalStep", "CHIEU_THEO_NHAN_VAT"]


# DC moves live in their own file; importing them here registers their effects
# and lets `from chibi.chieu import HeatVision` work like the Marvel moves.
from .chieu_dc import *  # noqa: E402,F401,F403
from .chieu_dc import CHIEU_DC  # noqa: E402

CHIEU_THEO_NHAN_VAT.update(CHIEU_DC)
__all__ += ["HeatVision", "FlyingPunch", "BatarangThrow", "LassoBind", "BraceletBlock"]

from .chieu_marvel2 import *  # noqa: E402,F401,F403
from .chieu_marvel2 import CHIEU_MARVEL2  # noqa: E402

CHIEU_THEO_NHAN_VAT.update(CHIEU_MARVEL2)
__all__ += ["SizeShift"]

from .chieu_marvel3 import *  # noqa: E402,F401,F403
from .chieu_marvel3 import CHIEU_MARVEL3  # noqa: E402

CHIEU_THEO_NHAN_VAT.update(CHIEU_MARVEL3)
__all__ += ["Flurry", "RingOrbit", "RingBarrage", "StaffSpin", "CardThrow"]
