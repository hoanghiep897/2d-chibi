"""Everyday people for short films: a kid and a mum. Same chibi rules; kids are
smaller (Look.scale), not differently proportioned.
"""

from __future__ import annotations

from .. import style as S
from ..character import Look, Pose
from ..svg import circle, path
from . import common as C

# ── Kid (Iron Man fan) ──────────────────────────────────────────────────────


def _kid_hair(uid: str, p: Pose) -> str:
    tuft = path("M 0.02 -0.58 Q 0.08 -0.78 0.20 -0.72 Q 0.12 -0.66 0.10 -0.58 Z", fill="#6b4226")
    return C.hair_cap("#6b4226", "side") + tuft


def _kid_shirt(uid: str, p: Pose) -> str:
    """Red fan tee with a printed arc-reactor circle."""
    reactor = circle(0.06, -0.86, 0.11, "#dff4ff", sw=S.DETAIL_LINE) + circle(0.06, -0.86, 0.05, "#7fd0ff",
                                                                              stroke=None)
    shorts = path("M -0.6 -0.42 L 0.6 -0.42 L 0.6 0.1 L -0.6 0.1 Z", fill="#3c5a99", stroke=None)
    return shorts + path("M -0.6 -0.42 L 0.6 -0.42", sw=S.DETAIL_LINE) + reactor


KID = Look(
    key="cau_be", name="Cậu bé", body_fill="#d6403a", hem="#f2f2f2",
    body_details=_kid_shirt, hair_front=_kid_hair, scale=0.8,
    tags=("tre-em",),
)

# ── Mum ─────────────────────────────────────────────────────────────────────


def _mum_body(uid: str, p: Pose) -> str:
    cardigan = (path("M -0.6 -1.3 L -0.10 -1.3 L 0.02 -0.2 L -0.6 -0.2 Z", fill="#e9c46a", stroke=None)
                + path("M 0.16 -1.3 L 0.6 -1.3 L 0.6 -0.2 L 0.12 -0.2 Z", fill="#e9c46a", stroke=None)
                + path("M -0.10 -1.3 L 0.02 -0.2 M 0.16 -1.3 L 0.12 -0.2", sw=S.DETAIL_LINE))
    buttons = "".join(circle(-0.02, y, 0.022, "#8a5a2b", stroke=None) for y in (-0.95, -0.7, -0.45))
    return cardigan + buttons


MUM = Look(
    key="me", name="Mẹ", body_fill="#4f8a8b", hem="#3b6a6b",
    body_details=_mum_body,
    hair_back=lambda u, p: C.long_hair_back("#5a3825", 0.55),
    hair_front=lambda u, p: C.hair_cap("#5a3825", "side"),
    tags=("nguoi-lon",),
)

CAST: dict[str, Look] = {look.key: look for look in (KID, MUM)}
