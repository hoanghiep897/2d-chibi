"""Signature moves for the second Marvel file (Ant-Man, Deadpool, Groot).

Imported at the bottom of chieu.py, so `from chibi.chieu import SizeShift` works.
"""

from __future__ import annotations

from dataclasses import dataclass

from .fx_registry import register_fx
from .motion import Action, Event, State, ease_out, on_twos
from .svg import circle, group, n

ANT_RED = "#c22d2d"


@dataclass(frozen=True)
class SizeShift(Action):
    """Ant-Man: shrink or grow. Both factors multiply the size the actor has now:
    `to=0.15` shrinks, `to=1/0.15` grows back, `frm=0.1, to=1.0` pops up from tiny
    (out of a gift box) to normal. Held on twos, feet stay on the ground; rings pulse
    out (grow) or in (shrink) and a pop lands at the end."""
    to: float = 1.0
    frm: float | None = None
    dur: float = 0.5

    def _base(self, st: State) -> float:
        return st.scale if self.frm is None else st.scale * self.frm

    def during(self, st: State, lt: float) -> State:
        base = self._base(st)
        u = ease_out(min(1.0, on_twos(lt) / self.dur))
        return st.with_(scale=base + (st.scale * self.to - base) * u)

    def commit(self, st: State) -> State:
        return st.with_(scale=st.scale * self.to)

    @property
    def hit(self) -> float:
        return self.end

    def events(self, st: State) -> list[Event]:
        grow = self.to >= (self.frm if self.frm is not None else 1.0)  # bigger at the end than at the start
        return [Event(self.start, "sfx", "whoosh"),
                Event(self.start, "fx", "size_rings", st.x, st.y - 0.5, dur=self.dur + 0.2,
                      params=(("grow", 1.0 if grow else 0.0),)),
                Event(self.end, "sfx", "pop")]


@register_fx("size_rings", "impact")
def _size_rings(scene, actor, e: Event, t: float) -> str:  # noqa: ANN001
    """Three red rings: growing pushes them out, shrinking pulls them in."""
    u = (t - e.t) / max(e.dur, 1e-6)
    if not 0 <= u < 1:
        return ""
    u = on_twos(u * e.dur) / e.dur
    grow = float(e.param("grow", 1.0)) > 0.5
    out = ""
    for i in range(3):
        k = (u + i * 0.22) % 1.0
        r = 0.3 + 1.2 * (k if grow else 1 - k)
        op = 0.8 * (1 - k)
        out += circle(0, 0, r, "none", stroke=ANT_RED, sw=0.05, extra=f'opacity="{n(op)}" stroke-dasharray="0.12 0.08"')
    return group(out, f"translate({n(e.x)} {n(e.y)})")


CHIEU_MARVEL2: dict[str, tuple[str, ...]] = {
    "ant_man": ("SizeShift",),
    "deadpool": ("PoofIn (máy dịch chuyển ở thắt lưng)", "Look deadpool_cushion: gối xì hơi"),
    "groot": ("Look groot_pot: chậu cây Groot con",),
    "bruce_banner": ("SizeShift(to=1.25) rồi PoofOut + PoofIn Hulk: hoá Hulk", "Look hulk_gauntlet + Snap: Hulk búng găng"),
}

__all__ = ["SizeShift", "CHIEU_MARVEL2"]
