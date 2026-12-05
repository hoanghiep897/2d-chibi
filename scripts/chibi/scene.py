"""Scene = background + actors (each with a list of actions) + camera + titles.

World units are D (one head width). Ground is y = 0. The camera frames the world;
titles and the white flash live in screen space. Layers are composed in the fixed
order kiem_tra.LAYER_ORDER: body < smoke < impact star < hands/props < words.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from functools import cached_property
from typing import Callable

from . import fx
from . import style as S
from .character import Look, draw
from .fx_registry import FX_HANDLERS
from .kiem_tra import LAYER_ORDER
from .motion import Action, Event, State, ease_in_out
from .svg import ellipse, group, n

IDLE_STEP = 12 / S.FPS  # breathing: hold each drawing half a second


@dataclass
class Actor:
    name: str
    look: Look
    x: float
    facing: int = 1
    expr: str = "binh_thuong"
    visible: bool = True
    actions: list[Action] = field(default_factory=list)

    def do(self, *actions: Action) -> "Actor":
        """Builder: append actions (kept in start order)."""
        self.actions = sorted([*self.actions, *actions], key=lambda a: a.start)
        return self

    def initial(self) -> State:
        st = State(x=self.x, facing=self.facing, visible=self.visible, scale=self.look.scale)
        return st.posed(expr=self.expr)

    def state_at(self, t: float) -> State:
        st = self.initial()
        for a in self.actions:
            if t >= a.end:
                st = a.commit(st)
            elif t >= a.start:
                st = a.during(st, t - a.start)
        return st

    def busy_at(self, t: float) -> bool:
        return any(a.start <= t < a.end for a in self.actions if a.dur > 0)

    def teleports_at(self, t: float) -> bool:
        dt = 1.5 / S.FPS
        return any(a.teleport and a.start - dt <= t <= a.end + dt for a in self.actions)

    def events(self) -> list[Event]:
        """Each action computes its effects from the state just BEFORE it starts;
        reading the state at its start would apply its own pose twice (so-loi.md #8)."""
        return [e for a in self.actions for e in a.events(self.state_at(a.start - 1e-6))]


@dataclass(frozen=True)
class CamKey:
    t: float
    cx: float | None = None   # None = default framing
    cy: float | None = None
    zoom: float = 1.0


@dataclass(frozen=True)
class Title:
    t: float
    dur: float
    words: str
    sub: str = ""


@dataclass(frozen=True)
class Caption:
    """Subtitle in screen space (dialogue text)."""
    t: float
    dur: float
    words: str


@dataclass(frozen=True)
class Voice:
    """A dialogue clip mixed into the soundtrack at t (any audio file ffmpeg reads)."""
    t: float
    path: str
    gain: float = 1.0


@dataclass(frozen=True)
class Decor:
    """A set piece or prop that is not an actor: table, sign, close-up insert.
    draw(scene, t) -> svg, in world units (screen=False) or screen pixels (screen=True),
    visible from t0 to t1, slotted into `layer` (fx_under sits above bodies, below hands)."""
    t0: float
    t1: float
    draw: Callable[["Scene", float], str]
    layer: str = "background"
    screen: bool = False
    busy: bool = False   # it animates on its own (insert shot): tighten_auto must not cut it


@dataclass
class Scene:
    duration: float
    background: Callable[["Scene"], str]
    actors: list[Actor] = field(default_factory=list)
    cam_keys: list[CamKey] = field(default_factory=list)
    titles: list[Title] = field(default_factory=list)
    captions: list[Caption] = field(default_factory=list)
    voices: list[Voice] = field(default_factory=list)
    decor: list[Decor] = field(default_factory=list)
    music: float = 0.0        # music level, 0 = none (plain loop, or `score` when given)
    score: list = field(default_factory=list)  # chibi.nhac Cue/Sting: music that follows the story
    time_map: Callable[[float], float] | None = None  # set by nhip.tighten: draft time -> film time
    caption_y: float = 0.8    # subtitle line, fraction of screen height
    width: int = 1920
    height: int = 1080
    fps: int = S.FPS
    d_px: float = 165.0
    ground_at: float = 0.84   # ground line as a fraction of screen height
    layer_order: tuple[str, ...] = LAYER_ORDER

    # ── geometry ──
    @property
    def world_w(self) -> float:
        return self.width / self.d_px

    @property
    def world_h(self) -> float:
        return self.height / self.d_px

    def actor(self, name: str) -> Actor:
        return next(a for a in self.actors if a.name == name)

    @cached_property
    def events(self) -> list[tuple[Actor, Event]]:
        return [(a, e) for a in self.actors for e in a.events()]

    # ── camera ──
    def _default_cam(self) -> tuple[float, float]:
        return self.world_w / 2, -(self.ground_at - 0.5) * self.world_h

    def camera_at(self, t: float) -> tuple[float, float, float]:
        dx, dy = self._default_cam()
        keys = sorted(self.cam_keys, key=lambda k: k.t) or [CamKey(0)]
        vals = [(k.t, k.cx if k.cx is not None else dx, k.cy if k.cy is not None else dy, k.zoom)
                for k in keys]
        if t <= vals[0][0]:
            _, cx, cy, z = vals[0]
        elif t >= vals[-1][0]:
            _, cx, cy, z = vals[-1]
        else:
            i = next(i for i in range(len(vals) - 1) if vals[i][0] <= t < vals[i + 1][0])
            (t0, x0, y0, z0), (t1, x1, y1, z1) = vals[i], vals[i + 1]
            u = ease_in_out((t - t0) / (t1 - t0))
            cx, cy, z = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u
        sx = sy = 0.0
        for _, e in self.events:
            if e.kind == "shake" and e.t <= t < e.t + e.dur:
                k = 1 - (t - e.t) / e.dur
                rng = random.Random(int(t * self.fps / 2) * 7 + int(e.t * 100))
                amp = float(e.param("amp", 0.1)) * k
                sx += rng.uniform(-amp, amp)
                sy += rng.uniform(-amp, amp)
        return cx + sx, cy + sy, z

    # ── drawing ──
    def actor_svg(self, actor: Actor, st: State, uid: str, t: float, opacity: float = 1.0
                  ) -> tuple[str, str, str]:
        """Public alias for effect drawers (clones, afterimages)."""
        return self._actor_svg(actor, st, uid, t, opacity)

    def _actor_svg(self, actor: Actor, st: State, uid: str, t: float, opacity: float = 1.0
                   ) -> tuple[str, str, str]:
        sy = st.sy
        if not actor.busy_at(t) and st.y == 0:  # idle breathing, held on halves
            sy *= 1.0 - 0.015 * (int(t / IDLE_STEP) % 2)
        k = st.scale
        tr = (f"translate({n(st.x)} {n(st.y)}) rotate({n(st.rot)} 0 {n(-1.1 * k)}) "
              f"scale({n(st.facing * k * st.sx)} {n(k * sy)})")
        layers = draw(st.look or actor.look, st.pose, uid)
        opacity *= st.alpha
        op = f'opacity="{n(opacity)}"' if opacity < 1 else ""
        return (group(layers.back, tr, op), group(layers.main, tr, op), group(layers.front, tr, op))

    def _event_svg(self, actor: Actor, e: Event, t: float) -> tuple[str, str]:
        """Return (layer, svg) for one active effect."""
        if e.name in FX_HANDLERS:
            layer, drawer = FX_HANDLERS[e.name]
            return layer, drawer(self, actor, e, t)
        lt = t - e.t
        st = actor.state_at(t)
        k = st.scale
        if e.name == "smoke":
            return "fx_under", fx.smoke_cloud(e.x, e.y, lt, float(e.param("size", 1.3)) * k, e.dur)
        if e.name == "dust":
            return "fx_under", fx.dust(e.x, e.y, lt)
        if e.name == "star":
            return "impact", fx.impact_star(e.x, e.y, lt, float(e.param("size", 0.5)), e.dur)
        if e.name == "word":
            return "text", fx.onomatopoeia(e.x, e.y, str(e.param("word")), lt, e.dur,
                                           size=float(e.param("size", 0.7)))
        if e.name == "speed_lines":
            return "shadows", fx.speed_lines(st.x, st.y, int(e.param("dir", 1)), lt, e.dur)
        if e.name == "ghosts":
            out = ""
            for back, op in ((0.08, 0.18), (0.04, 0.32)):
                gst = actor.state_at(max(t - back, 0))
                out += self._actor_svg(actor, gst, f"{actor.name}g{int(back * 100)}", t, op)[1]
            return "shadows", out
        if e.name == "exclaim":
            return "text", fx.exclaim(st.x + 0.45 * st.facing * k, st.y - 2.2 * k, lt, e.dur)
        if e.name == "bubble":
            return "text", fx.bubble(st.x + 0.35 * st.facing * k, st.y - 2.25 * k,
                                     str(e.param("words")), lt, e.dur)
        if e.name == "lightning":
            return "impact", fx.lightning(e.x + 0.6, e.y - self.world_h, e.x, e.y, lt, e.dur)
        return "impact", ""

    def frame_svg(self, t: float) -> str:
        world: dict[str, list[str]] = {name: [] for name in self.layer_order}
        screen: dict[str, list[str]] = {name: [] for name in self.layer_order}
        world["background"].append(self.background(self))
        for d in self.decor:
            if d.t0 <= t < d.t1:
                (screen if d.screen else world)[d.layer].append(d.draw(self, t))
        for actor in self.actors:
            st = actor.state_at(t)
            if not st.visible or st.alpha <= 0:
                continue
            w = 0.9 * st.scale / (1 + abs(st.y) * 0.6)
            world["shadows"].append(ellipse(st.x, 0.02, w / 2, 0.07, "#000000", stroke=None,
                                            extra='opacity="0.12"'))
            back, main, front = self._actor_svg(actor, st, actor.name, t)
            world["back"].append(back)
            world["main"].append(main)
            world["front"].append(front)
        flash = 0.0
        for actor, e in self.events:
            if not e.t <= t < e.t + e.dur:
                continue
            if e.kind == "fx":
                layer, svg = self._event_svg(actor, e, t)
                world[layer].append(svg)
            elif e.kind == "flash":
                flash = max(flash, float(e.param("amp", 0.6)) * (1 - (t - e.t) / e.dur))
        for ti in self.titles:
            screen["text"].append(fx.title_card(self.width, self.height, ti.words, ti.sub,
                                                t - ti.t, ti.dur))
        for c in self.captions:
            screen["text"].append(fx.caption(self.width, self.height, c.words, t - c.t, c.dur,
                                             self.caption_y))
        screen["overlay"].append(fx.screen_flash(self.width, self.height, flash))

        cx, cy, z = self.camera_at(t)
        cam = (f"translate({n(self.width / 2)} {n(self.height / 2)}) scale({n(self.d_px * z)}) "
               f"translate({n(-cx)} {n(-cy)})")
        body = "".join(group("".join(world[name]), cam) + "".join(screen[name])
                       for name in self.layer_order)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
                f'viewBox="0 0 {self.width} {self.height}">{body}</svg>')

    def sound_events(self) -> list[Event]:
        return sorted((e for _, e in self.events if e.kind == "sfx"), key=lambda e: e.t)


def frame_times(scene: Scene) -> list[float]:
    return [i / scene.fps for i in range(int(math.ceil(scene.duration * scene.fps)))]


# Register every move effect (portal, arcs, beams...) so a scene can fire them with
# Effect(...) without importing chieu itself (so-loi.md #17).
from . import chieu as _chieu  # noqa: E402,F401
from . import tuong_tac as _tuong_tac  # noqa: E402,F401  (hug, swing-in web, "?" mark)
from . import hai as _hai  # noqa: E402,F401  (farts, stink clouds)
