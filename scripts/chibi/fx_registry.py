"""Registry of effect drawers, so new moves can add effects without editing scene.py.

    @register_fx("beam", layer="impact")
    def _beam(scene, actor, event, t) -> str: ...

The scene calls the drawer for every active event with that name and puts the SVG
in `layer` (one of kiem_tra.LAYER_ORDER).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from .motion import Event
    from .scene import Actor, Scene

Drawer = Callable[["Scene", "Actor", "Event", float], str]
FX_HANDLERS: dict[str, tuple[str, Drawer]] = {}


def register_fx(name: str, layer: str = "impact") -> Callable[[Drawer], Drawer]:
    def wrap(fn: Drawer) -> Drawer:
        FX_HANDLERS[name] = (layer, fn)
        return fn
    return wrap
