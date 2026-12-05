"""Dialogue helper: one call puts a recorded line in the film.

    voices, caps = [], []
    add_line(kid, 5.5, "voice/01.wav", "Mom! It's Iron Man!", voices, caps, wide=True)
    Scene(..., voices=voices, captions=caps)

It adds the lip flap (Talk, driven by the clip's loudness), the voice clip on the
soundtrack, and the subtitle for as long as the clip plays (plus a short tail).
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from .audio import clip_duration, load_clip
from .motion import Talk
from .scene import Actor, Caption, Voice

SILENT_PEAK = 0.01  # about -40 dBFS: anything quieter is a bad cut, not a line


def add_line(actor: Actor | None, t: float, clip: str | Path, words: str, voices: list[Voice],
             captions: list[Caption], wide: bool = False, gain: float = 1.0, tail: float = 0.35) -> float:
    """Returns the time the line ends. actor=None for an off-screen voice."""
    clip = str(clip)
    peak = float(np.abs(load_clip(clip)).max(initial=0.0))
    if peak < SILENT_PEAK:
        raise ValueError(f"{clip}: the clip is silent (peak {peak:.4f}); re-cut it from the recording "
                         "with -af atrim=start=..., not -ss after the input (so-loi.md #21)")
    dur = clip_duration(clip)
    if actor is not None:
        actor.do(Talk(t, dur, clip=clip, wide=wide))
    voices.append(Voice(t, clip, gain))
    captions.append(Caption(t, dur + tail, words))
    return t + dur


def trim_overlaps(captions: list[Caption]) -> list[Caption]:
    """New list where each subtitle ends no later than the next one starts, so quick
    back-and-forth lines never stack two subtitles on screen."""
    ordered = sorted(captions, key=lambda c: c.t)
    return [replace(c, dur=min(c.dur, nxt.t - c.t)) if nxt.t > c.t else c
            for c, nxt in zip(ordered, ordered[1:])] + ordered[-1:]
