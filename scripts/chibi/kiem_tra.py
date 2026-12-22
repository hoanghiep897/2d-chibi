"""Self-checks for the classic mistakes logged in references/so-loi.md.

Character checks (check_looks) run before every export.
Scene checks (check_scene) run before every scene render.
"""

from __future__ import annotations

import io
from dataclasses import replace
from typing import TYPE_CHECKING

import numpy as np
from PIL import Image

from . import style as S
from .character import PORTRAIT_BASE, PORTRAIT_D, Look, Pose, draw, portrait_svg
from .render import _cairosvg

if TYPE_CHECKING:
    from .scene import Scene

SIZE = 320
D_PX = SIZE / PORTRAIT_D


def _raster(svg: str) -> np.ndarray:
    png = _cairosvg().svg2png(bytestring=svg.encode("utf-8"))
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGBA")).astype(int)


def _eye_box(look: Look) -> tuple[slice, slice]:
    """Pixel box around both eyes in portrait_svg coordinates."""
    d = D_PX * look.scale
    cx, base = SIZE * 0.47, SIZE * PORTRAIT_BASE
    hy = base + S.HEAD_CY * d
    x0 = cx + (S.FACE_SHIFT - S.EYE_DX - 0.06) * d
    x1 = cx + (S.FACE_SHIFT + S.EYE_DX + 0.06) * d
    y0, y1 = hy + (S.EYE_Y - 0.08) * d, hy + (S.EYE_Y + 0.08) * d
    return slice(int(y0), int(y1)), slice(int(x0), int(x1))


def check_eyes_visible(look: Look) -> str | None:
    """Hair / helmet must not cover the eyes (so-loi.md #4)."""
    if look.mask_eyes:
        return None
    bare = replace(look, hair_front=None, headwear=None)
    a = _raster(portrait_svg(look, Pose(), SIZE, uid="ka"))
    b = _raster(portrait_svg(bare, Pose(), SIZE, uid="kb"))
    ys, xs = _eye_box(look)
    diff = np.abs(a[ys, xs, :3] - b[ys, xs, :3]).sum(axis=2) > 60
    if diff.mean() > 0.08:
        return f"{look.key}: tóc/mũ che mắt ({diff.mean():.0%} vùng mắt bị đổi)"
    return None


def check_proportion(look: Look) -> str | None:
    """Bare figure (no hair, hat, prop, cape) must be 2.0D–2.3D tall."""
    # measured at scale 1: proportions do not depend on size, and a big close-up scale
    # would be cropped by the fixed portrait canvas and read as too short (so-loi.md #24)
    bare = replace(look, hair_front=None, hair_back=None, headwear=None, prop=None, cape=None,
                   face_extra=None, scale=1.0)
    img = _raster(portrait_svg(bare, Pose(show_front_hand=False), SIZE, uid="kp"))
    rows = np.where(img[:, :, 3].max(axis=1) > 0)[0]
    h = (rows[-1] - rows[0]) / D_PX
    if not 2.0 <= h <= 2.3:
        return f"{look.key}: chiều cao {h:.2f}D nằm ngoài 2.0–2.3D"
    return None


def check_prop_above_hand(look: Look) -> str | None:
    """The prop must be drawn after (above) the front hand (so-loi.md #2)."""
    if not look.prop:
        return None
    front = draw(look, Pose(glow=1.0), uid="kz").front
    hand_at = front.find("<circle")
    prop_at = front.find("<g", max(hand_at, 0))
    if hand_at < 0 or prop_at < hand_at:
        return f"{look.key}: đạo cụ không nằm trên bàn tay"
    return None


def check_expressions(look: Look) -> str | None:
    """Every humanoid needs six different expressions."""
    if not look.humanoid:
        return None
    seen = {draw(look, Pose(expr=e), uid="ke").main for e in S.EXPRESSIONS}
    if len(seen) < len(S.EXPRESSIONS):
        return f"{look.key}: chỉ có {len(seen)}/6 biểu cảm khác nhau"
    return None


def check_looks(looks: list[Look]) -> list[str]:
    checks = (check_expressions, check_prop_above_hand, check_proportion, check_eyes_visible)
    seen, every = set(), []
    for look in looks:  # second costumes (Look.alt) are checked too
        for lk in (look, look.alt):
            if lk is not None and lk.key not in seen:
                seen.add(lk.key)
                every.append(lk)
    return [msg for look in every for c in checks if (msg := c(look))]


# ── Scene checks ────────────────────────────────────────────────────────────

LAYER_ORDER = ("background", "shadows", "back", "main", "fx_under", "impact", "front", "text",
               "overlay")


def check_scene(scene: "Scene", jump_limit: float = 0.2, hop_limit: float = 0.3) -> list[str]:
    """Position must not jump where one action hands over to the next: the
    'snapped back to the start spot between beats' bug (so-loi.md #3).
    Fast moves inside a dash or a throw are fine; only teleports may jump.
    A small vertical snap (startle hop, <= hop_limit) is an Animate hard key, allowed.
    A grunt or face change that starts or stops in the middle of a run is not a hand-over."""
    problems = []
    if tuple(scene.layer_order) != LAYER_ORDER:
        problems.append(f"thứ tự lớp sai: {scene.layer_order}")
    dt = 1.0 / scene.fps
    for actor in scene.actors:
        bounds = sorted({b for a in actor.actions for b in (a.start, a.end)
                         if dt <= b < scene.duration})
        for tb in bounds:
            if any(getattr(a, "dx", 0) and a.start < tb - dt and tb + dt < a.end for a in actor.actions):
                continue
            before, after = actor.state_at(tb - dt), actor.state_at(tb + 1e-6)
            jump, hop = abs(after.x - before.x), abs(after.y - before.y)
            if (jump > jump_limit or hop > hop_limit) and not actor.teleports_at(tb):
                problems.append(f"{actor.name}: nhảy vị trí {max(jump, hop):.2f}D ở {tb:.2f}s "
                                "(động tác mới không bắt đầu từ chỗ động tác cũ kết thúc)")
    return problems
