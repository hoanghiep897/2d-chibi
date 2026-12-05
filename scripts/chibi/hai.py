"""Toilet-humour gags: farts, stink clouds, gagging on the smell.

    hulk.do(Fart(4.0, big=True, word="BRAAAP!"))    # squat, blast, green cloud, shake
    cap.do(Gag(4.6, dur=1.2))                       # wobbles, green stink lines round the head
    Effect(2.0, name="stink", x=1.5, y=-0.4, life=3.0, sound="fart")   # nobody owns up
    iron.do(PeeDance(0.0, dur=3.0))                 # bursting to go: knees in, foot to foot
    iron.do(Strain(2.0, dur=1.5))                   # can't lift it: reach down, shake, sweat
    Effect(5.0, name="censor", x=2.0, y=-0.5, life=2.0, params=(("w", 2.4),))   # black bar

Sounds: `fart`, `fart_big`, `pee` (a soft trickle), `drip`, `gurgle` (stomach) (chibi/audio.py). Censor a swear word inside a voice clip
with `audio.bleep_span(clip, t0, t1)`; the `bleep` sound is the bare tone.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .fx_registry import register_fx
from .motion import Action, Event, State, held_u, on_twos
from .svg import circle, ellipse, group, n, path, poly, rect, text

STINK_GREEN = "#9bc53d"
STINK_DARK = "#6f9a2a"
STINK_LINE = "#5d8a1f"
SWEAT_BLUE = "#7cc6f2"
TP_WHITE = "#fbfaf6"
BRAWL_GREY = "#ece8df"


def stink_cloud(x: float, y: float, lt: float, size: float = 1.0, life: float = 2.5) -> str:
    """Lumpy green cloud that swells, drifts up and fades, with wavy stink lines rising
    out of it. Held on twos like the grey smoke."""
    if lt < 0 or lt > life:
        return ""
    lt = on_twos(lt)
    u = lt / life
    grow = min(1.0, lt / 0.35)
    fade = 1.0 - max(0.0, (u - 0.65) / 0.35)
    s = size * (0.35 + 0.65 * grow) * (1 + 0.25 * u)
    rng = random.Random(int(x * 31) + 7)
    lumps = [(math.cos(a) * 0.5, math.sin(a) * 0.3, 0.3 + rng.uniform(-0.04, 0.06))
             for a in (i * math.tau / 7 + rng.uniform(-0.2, 0.2) for i in range(7))]
    lumps.append((0, -0.05, 0.42))
    wob = 0.03 * math.sin(lt * 9)
    rim = "".join(circle(lx * s, ly * s + wob, (lr + 0.05) * s, STINK_DARK, stroke=None) for lx, ly, lr in lumps)
    face = "".join(circle(lx * s - 0.03 * s, ly * s - 0.03 * s + wob, lr * s, STINK_GREEN, stroke=None)
                   for lx, ly, lr in lumps)
    lines = ""
    for i in (-1, 0, 1):
        h = (0.35 + 0.5 * grow) * s
        sway = 0.08 * s * (1 if (int(lt * 6) + i) % 2 else -1)
        x0, y0 = i * 0.32 * s, -0.35 * s - 0.1 * s * abs(i)
        lines += path(f"M {n(x0)} {n(y0)} q {n(sway)} {n(-h / 4)} 0 {n(-h / 2)} "
                      f"q {n(-sway)} {n(-h / 4)} 0 {n(-h / 2)}", stroke=STINK_LINE, sw=0.06 * size)
    return group(rim + face + lines, f"translate({n(x)} {n(y - 0.3 * u * size)})",
                 f'opacity="{n(0.75 * max(fade, 0.0))}"')


def stench_lines(x: float, y: float, lt: float, k: float = 1.0) -> str:
    """Three short wavy green lines wriggling round a head (someone smelling it)."""
    if lt < 0:
        return ""
    flip = 1 if int(lt * 12) // 2 % 2 else -1
    out = ""
    for dx, dy, r in ((-0.55, -0.35, -20), (0.6, -0.4, 20), (0.0, -0.75, 0)):
        w = 0.06 * flip
        d = f"M 0 0 q {n(w)} -0.08 0 -0.16 q {n(-w)} -0.08 0 -0.16"
        out += group(path(d, stroke=STINK_LINE, sw=0.05),
                     f"translate({n(x + dx * k)} {n(y + dy * k)}) rotate({r}) scale({n(k)})")
    return out


@dataclass(frozen=True)
class Fart(Action):
    """Lean, squat, let rip: green cloud behind, the sound, an optional word.
    big=True is the thunder-class one: longer, flash and screen shake."""
    big: bool = False
    word: str = ""
    dur: float = 0.9
    cloud_life: float = 2.5

    def during(self, st: State, lt: float) -> State:
        u = held_u(lt, self.dur)
        if u < 0.2:
            k = u / 0.2
            return st.with_(rot=st.rot - 6 * k * st.facing, sy=1 - 0.06 * k)
        jitter = 0.02 * (1 if int(lt * 24) // 2 % 2 else -1) if self.big else 0.0
        k = 1 - max(0.0, (u - 0.8) / 0.2)
        return st.with_(x=st.x + jitter, rot=st.rot - 6 * k * st.facing, sy=1 - 0.06 * k,
                        sx=1 + 0.04 * k).posed(head_dy=0.03 * k)

    def events(self, st: State) -> list[Event]:
        go = self.start + self.dur * 0.2
        k = st.scale
        bx, by = st.x - 0.35 * st.facing * k, st.y - 0.45 * k
        size = (1.3 if self.big else 1.0) * k
        out = [Event(go, "sfx", "fart_big" if self.big else "fart"),
               Event(go, "fx", "stink", bx, by, dur=self.cloud_life * (1.4 if self.big else 1.0),
                     params=(("size", size),))]
        if self.word:
            # in front of the actor, not behind: characters face into the frame, so that side has room
            out.append(Event(go, "fx", "word", st.x + 0.4 * st.facing * k, by - 0.6 * k, dur=0.9,
                             params=(("word", self.word), ("size", 0.55 if self.big else 0.42))))
        if self.big:
            out += [Event(go, "shake", "fart", params=(("amp", 0.12),), dur=0.6),
                    Event(go, "flash", "fart", params=(("amp", 0.35),), dur=0.2)]
        return out


@dataclass(frozen=True)
class Gag(Action):
    """Caught the smell: body wobbles side to side, green stench lines round the head."""
    dur: float = 1.2

    def during(self, st: State, lt: float) -> State:
        swing = 5 * (1 if int(lt * 24) // 3 % 2 else -1)
        return st.with_(rot=st.rot + swing).posed(head_dy=0.02)

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "stench", dur=self.dur, follow=True)]


@dataclass(frozen=True)
class PeeDance(Action):
    """Bursting to go: knees squeezed in, hopping foot to foot, both hands clutched low in front."""
    dur: float = 2.0

    def during(self, st: State, lt: float) -> State:
        side = 1 if int(lt * 24) // 4 % 2 else -1
        return st.with_(x=st.x + 0.04 * side, rot=st.rot - 3 * side, sy=0.97).posed(
            hand_front=(-0.18, 0.12), hand_back=(0.2, 0.12), show_back_hand=True, show_prop=False)


@dataclass(frozen=True)
class Strain(Action):
    """Trying to lift something that won't budge: hand down at `at` (offset from the
    default hand spot), leaning back, shaking, sweat flying off the head."""
    dur: float = 1.5
    at: tuple[float, float] = (0.15, 0.3)

    def during(self, st: State, lt: float) -> State:
        jit = 0.02 * (1 if int(lt * 24) // 2 % 2 else -1)
        return st.with_(x=st.x + jit, rot=st.rot - 8 * st.facing, sy=0.96).posed(
            hand_front=self.at, head_dy=0.03, show_prop=False)

    def events(self, st: State) -> list[Event]:
        return [Event(self.start, "fx", "sweat", dur=self.dur, follow=True)]


def sweat_drops(x: float, y: float, lt: float, k: float = 1.0) -> str:
    """Three drops popping off the top of the head, on a 0.4 s loop."""
    out = ""
    for i, (dx, dy) in enumerate(((-0.75, -0.25), (0.75, -0.3), (-0.45, -0.75))):
        u = ((lt + i * 0.13) % 0.4) / 0.4
        px, py = x + dx * k * (0.6 + 0.4 * u), y + dy * k * (0.6 + 0.4 * u)
        out += group(path("M 0 -0.1 Q 0.07 0 0 0.06 Q -0.07 0 0 -0.1 Z", fill=SWEAT_BLUE, sw=0.02),
                     f"translate({n(px)} {n(py)}) scale({n(k * 1.3)})")
    return out


def censor_bar(x: float, y: float, w: float, h: float = 0.42) -> str:
    """The TV black bar: covers whatever is happening, says so in white."""
    return rect(x - w / 2, y - h / 2, w, h, "#111111", stroke=None) + \
        text(x, y + h * 0.18, "CENSORED", h * 0.5, "#ffffff", stroke=None)


@dataclass(frozen=True)
class Bellyache(Action):
    """Stomach growling: both hands on the belly, hunched over, wobbling; the `gurgle` sound.
    sweat=True adds drops flying off the head (it is getting urgent)."""
    dur: float = 1.4
    sweat: bool = False

    def during(self, st: State, lt: float) -> State:
        wob = 2.5 * math.sin(lt * 14)
        return st.with_(rot=st.rot + 4 * st.facing + wob, sy=0.95).posed(
            hand_front=(-0.22, -0.02), hand_back=(0.12, -0.02), show_back_hand=True, head_dy=0.04)

    def events(self, st: State) -> list[Event]:
        out = [Event(self.start, "sfx", "gurgle")]
        if self.sweat:
            out.append(Event(self.start, "fx", "sweat", dur=self.dur, follow=True))
        return out


def toilet_roll(x: float, y: float, k: float = 1.0) -> str:
    """A toilet roll lying on its side, centred on (x, y), 0.34 x 0.26 at k=1, with a sheet hanging."""
    body = rect(-0.17, -0.13, 0.32, 0.26, TP_WHITE, sw=0.03, rx=0.03)
    sheet = path("M -0.17 0.0 L -0.17 0.24 L -0.04 0.24 L -0.04 0.13", fill=TP_WHITE, sw=0.025)
    perf = path("M -0.17 0.16 L -0.04 0.16", stroke="#c9c4b8", sw=0.012)
    quilt = "".join(path(f"M {n(xx)} -0.11 L {n(xx)} 0.11", stroke="#e4e0d6", sw=0.012) for xx in (-0.08, 0.02))
    end = ellipse(0.15, 0.0, 0.055, 0.13, "#f0eee8", sw=0.03)
    hole = ellipse(0.15, 0.0, 0.025, 0.055, "#c9a46b", sw=0.015)
    return group(sheet + perf + body + quilt + end + hole, f"translate({n(x)} {n(y)}) scale({n(k)})")


def toilet_roll_prop(uid: str, p) -> str:  # noqa: ANN001
    """Look.prop: a toilet roll held up in the hand."""
    return toilet_roll(0.0, -0.16, 0.9)


def _star_shape(x: float, y: float, r: float, fill: str) -> str:
    pts = [(x + math.cos(a) * (r if i % 2 == 0 else r * 0.45), y + math.sin(a) * (r if i % 2 == 0 else r * 0.45))
           for i, a in enumerate(-math.pi / 2 + j * math.pi / 5 for j in range(10))]
    return path(poly(pts), fill=fill, sw=0.025)


def brawl_cloud(x: float, y: float, lt: float, size: float = 1.0, life: float = 2.0,
                colors: tuple[str, ...] = ("#c8312e", "#2f5fb3", "#6bab3d")) -> str:
    """The cartoon fight cloud: a jittering dust ball with fists and feet poking out and
    stars popping round it. Hide the fighters (Vanish) while it rolls. Held on twos."""
    if lt < 0 or lt > life:
        return ""
    lt = on_twos(lt)
    beat = round(lt * 12)                                 # a new tangle every 2 frames (round: on_twos floats)
    rng = random.Random(beat * 7 + int(x * 10))
    grow = min(1.0, lt / 0.15)
    fade = 1.0 - max(0.0, (lt - (life - 0.2)) / 0.2)
    s = size * (0.4 + 0.6 * grow)
    limbs = ""
    for i in range(4):
        a = rng.uniform(0, math.tau)
        ex, ey = math.cos(a) * 0.95 * s, math.sin(a) * 0.62 * s
        ox, oy = ex * 1.45, ey * 1.45
        limbs += path(f"M {n(ex)} {n(ey)} L {n(ox)} {n(oy)}", stroke=colors[i % len(colors)], sw=0.11 * s)
        if i % 2 == 0:
            limbs += circle(ox, oy, 0.12 * s, colors[i % len(colors)], sw=0.03)        # fist
        else:
            limbs += ellipse(ox, oy, 0.15 * s, 0.08 * s, "#3a3a3a", sw=0.03)          # boot
    lumps = ""
    for i in range(9):
        a = i * math.tau / 9 + rng.uniform(-0.15, 0.15)
        lumps += circle(math.cos(a) * 0.72 * s, math.sin(a) * 0.45 * s, (0.42 + rng.uniform(-0.05, 0.05)) * s,
                        BRAWL_GREY, sw=0.035)
    core = ellipse(0, 0, 0.9 * s, 0.6 * s, BRAWL_GREY, stroke=None)
    stars = "".join(_star_shape(rng.uniform(-1.1, 1.1) * s, rng.uniform(-0.9, 0.5) * s, 0.13 * s, "#f6d23a")
                    for _ in range(2))
    lines = "".join(path(f"M {n(rng.uniform(-0.5, 0.5) * s)} {n(rng.uniform(-0.3, 0.3) * s)} l 0.12 -0.1",
                         stroke="#8f8a80", sw=0.03) for _ in range(3))
    dx = 0.04 * s * (1 if beat % 2 else -1)
    return group(limbs + lumps + core + lines + stars, f"translate({n(x + dx)} {n(y)})",
                 f'opacity="{n(max(fade, 0.0))}"')


@register_fx("stink", "fx_under")
def _stink(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    return stink_cloud(e.x, e.y, t - e.t, float(e.param("size", 1.0)), e.dur)


@register_fx("stench", "front")
def _stench(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    st = actor.state_at(t)
    return stench_lines(st.x, st.y - 1.35 * st.scale, t - e.t, st.scale)


@register_fx("sweat", "front")
def _sweat(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    st = actor.state_at(t)
    return sweat_drops(st.x, st.y - 1.5 * st.scale, on_twos(t - e.t), st.scale)


@register_fx("censor", "front")
def _censor(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    return censor_bar(e.x, e.y, float(e.param("w", 1.6)), float(e.param("h", 0.42)))


@register_fx("brawl", "front")
def _brawl(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    cols = tuple(str(e.param("colors", "#c8312e,#2f5fb3,#6bab3d")).split(","))
    return brawl_cloud(e.x, e.y, t - e.t, float(e.param("size", 1.0)), e.dur, cols)


__all__ = ["Fart", "Gag", "PeeDance", "Strain", "Bellyache", "stink_cloud", "stench_lines", "sweat_drops",
           "censor_bar", "toilet_roll", "toilet_roll_prop", "brawl_cloud", "STINK_GREEN"]
