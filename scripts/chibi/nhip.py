"""Pacing: find the dead air (everyone standing still, nobody talking) and cut it out.

    scene = Scene(...)                       # write the film on a loose timeline
    print(find_idle(scene))                  # [(6.95, 10.1), (33.6, 37.0), ...]
    return tighten_auto(scene)               # keeps a short beat for each reaction

A moment is "busy" when a line is playing, any visible actor's state changes (moves,
turns, swaps expression), an effect or shake is on screen, or the camera moves.
Idle breathing and a slow camera drift do not count. A cut keeps `lead` seconds after the last change (so
the viewer sees the reaction) and `tail` before the next one, and removes the rest.

tighten() shifts every time in the scene: actions, voices, captions, titles, camera
keys and decor (decor drawers still receive the old time, so their own animation stays).
A decor drawer that reads an actor must convert first: actor.state_at(live_time(sc, t)).
"""

from __future__ import annotations

from dataclasses import astuple, replace

from . import style as S
from .audio import clip_duration
from .scene import Actor, Caption, Decor, Scene, Title

STEP = 2 / S.FPS     # one held drawing
LEAD = 0.5           # keep this long after the last change: time to read the reaction
TAIL = 0.17          # and this long before the next thing happens
MIN_IDLE = 0.9       # leave shorter pauses alone
END_HOLD = 1.2       # after the last busy moment, end the film this much later
CAM_PAN = 0.25       # D per second: a slower camera drift is not "something happening"
CAM_ZOOM = 0.03      # relative zoom change per second, same idea

Cuts = list[tuple[float, float]]


def _key(st) -> tuple:  # noqa: ANN001
    return tuple(round(v, 4) if isinstance(v, float) else v for v in astuple(st))


def busy_at(scene: Scene, t: float, step: float = STEP) -> bool:
    """True if anything the viewer would notice happens between t and t + step."""
    for v in scene.voices:
        if v.t - 0.1 <= t <= v.t + clip_duration(v.path) + 0.1:
            return True
    for ti in scene.titles:
        if ti.t <= t < ti.t + ti.dur:
            return True
    for d in scene.decor:
        if d.busy and d.t0 <= t < d.t1:
            return True
    for _, e in scene.events:
        if e.kind in ("fx", "shake", "flash") and e.t - step < t < e.t + e.dur:
            return True
    for a in scene.actors:
        s0, s1 = a.state_at(t), a.state_at(t + step)
        if (s0.visible or s1.visible) and _key(s0) != _key(s1):
            return True
    (x0, y0, z0), (x1, y1, z1) = scene.camera_at(t), scene.camera_at(t + step)
    pan = max(abs(x1 - x0), abs(y1 - y0)) / step
    return pan > CAM_PAN or abs(z1 - z0) / max(z0, 1e-6) / step > CAM_ZOOM


def find_idle(scene: Scene, min_len: float = MIN_IDLE, step: float = STEP) -> Cuts:
    """Stretches of at least min_len seconds where nothing changes."""
    out: Cuts = []
    start = None
    n = int(scene.duration / step)
    for i in range(n + 1):
        t = i * step
        if not busy_at(scene, t, step) and t < scene.duration:
            start = t if start is None else start
            continue
        if start is not None and t - start >= min_len:
            out.append((round(start, 4), round(t, 4)))
        start = None
    return out


def _frames(sec: float) -> float:
    """Round a cut length down to whole held drawings, so the drawing rhythm stays on twos."""
    return int(sec / STEP + 1e-6) * STEP


def plan_cuts(scene: Scene, lead: float = LEAD, tail: float = TAIL, min_len: float = MIN_IDLE,
              end_hold: float = END_HOLD) -> Cuts:
    cuts: Cuts = []
    for a, b in find_idle(scene, min_len):
        if b >= scene.duration - STEP:            # the film's last pause: end it end_hold later
            length = _frames(scene.duration - (a + end_hold))
            if length > 0:
                cuts.append((round(scene.duration - length, 4), scene.duration))
            continue
        length = _frames(b - tail - (a + lead))
        if length > 0:
            cuts.append((round(a + lead, 4), round(a + lead + length, 4)))
    return cuts


class TimeMap:
    """Old timeline -> new timeline with the cut stretches removed (and back)."""

    def __init__(self, cuts: Cuts) -> None:
        self.cuts = sorted(cuts)
        for (a0, b0), (a1, _) in zip(self.cuts, self.cuts[1:]):
            if a1 < b0:
                raise ValueError(f"cắt chồng nhau: ({a0}, {b0}) và ({a1}, ...)")

    def __call__(self, t: float) -> float:
        removed = 0.0
        for a, b in self.cuts:
            if t >= b:
                removed += b - a
            elif t > a:
                return a - removed
        return t - removed

    def back(self, u: float) -> float:
        """New time -> old time (a moment inside a cut is never shown)."""
        removed = 0.0
        for a, b in self.cuts:
            if u >= a - removed:
                removed += b - a
            else:
                break
        return u + removed


def _check_voices(scene: Scene, cuts: Cuts) -> None:
    for v in scene.voices:
        end = v.t + clip_duration(v.path)
        for a, b in cuts:
            if a < end and v.t < b:
                raise ValueError(f"không được cắt giữa câu thoại {v.path} ({v.t:.2f}–{end:.2f}s) bằng ({a}, {b})")


def _move_action(a, m: TimeMap):  # noqa: ANN001, ANN202
    start = m(a.start)
    if a.dur <= 0:
        return replace(a, start=start)
    return replace(a, start=start, dur=max(STEP, m(a.end) - start))  # a held pose spanning a cut gets shorter


def tighten(scene: Scene, cuts: Cuts) -> Scene:
    """A copy of the scene with the given (start, end) stretches removed."""
    if not cuts:
        return scene
    _check_voices(scene, cuts)
    m = TimeMap(cuts)
    actors = [Actor(a.name, a.look, a.x, a.facing, a.expr, a.visible, [_move_action(x, m) for x in a.actions])
              for a in scene.actors]

    def span(t: float, dur: float) -> tuple[float, float]:
        t2 = m(t)
        return t2, m(t + dur) - t2

    def decor(d: Decor) -> Decor:
        draw = d.draw
        return replace(d, t0=m(d.t0), t1=m(d.t1), draw=lambda sc, t: draw(sc, m.back(t)))

    return replace(
        scene,
        duration=m(scene.duration),
        actors=actors,
        cam_keys=[replace(k, t=m(k.t)) for k in scene.cam_keys],
        titles=[Title(*span(x.t, x.dur), x.words, x.sub) for x in scene.titles],
        captions=[Caption(*span(c.t, c.dur), c.words) for c in scene.captions],
        voices=[replace(v, t=m(v.t)) for v in scene.voices],
        decor=[decor(d) for d in scene.decor],
        score=[replace(c, t0=m(c.t0), t1=m(c.t1)) if hasattr(c, "t0") else replace(c, t=m(c.t))
               for c in scene.score],
        time_map=(lambda t, prev=scene.time_map: m(prev(t))) if scene.time_map else m,
    )


def live_time(scene: Scene, t: float) -> float:
    """Draft time (what decor drawers receive) -> film time (what actors use)."""
    return scene.time_map(t) if scene.time_map else t


def tighten_auto(scene: Scene, **kw: float) -> Scene:
    """Find the dead air and cut it (kw: lead, tail, min_len, end_hold)."""
    return tighten(scene, plan_cuts(scene, **kw))


__all__ = ["busy_at", "find_idle", "plan_cuts", "tighten", "tighten_auto", "live_time", "TimeMap"]
