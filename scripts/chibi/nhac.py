"""Original synthesised score for short comedy films: music cues that follow the story
and one-shot stings on the punchlines. Numpy only, no samples, no attribution needed.

    from chibi.nhac import Cue, Sting
    score = [Cue(0.0, 2.9, "mystery"), Sting(2.4, "reveal"),
             Cue(3.1, 5.2, "sneaky"), Sting(7.0, "boing"), ...]
    Scene(..., music=0.35, score=score)

Cues (STYLES) duck under dialogue. Stings (STINGS) do not: put them in the gaps,
just after a line ends, so the joke lands on silence. Leave some beats with no
music at all; an awkward pause is funnier than a wall of sound.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Callable

import numpy as np

from .audio import SR

PEAK = 0.7          # stings are normalised to this peak before their level
CUE_RMS = 0.125     # cues are matched by loudness (about -18 dB RMS), peaks capped at CUE_PEAK
CUE_PEAK = 0.95
FADE_IN, FADE_OUT = 0.06, 0.3


@dataclass(frozen=True)
class Cue:
    """A stretch of music in one style, from t0 to t1 seconds."""
    t0: float
    t1: float
    style: str
    level: float = 1.0


@dataclass(frozen=True)
class Sting:
    """A one-shot musical accent starting at t."""
    t: float
    name: str
    level: float = 1.0


# ── notes and building blocks ───────────────────────────────────────────────

_SEMI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(note: str) -> float:
    """'A4' -> 440.0. Accepts sharps and flats: 'C#3', 'Bb2'."""
    semi, rest = _SEMI[note[0]], note[1:]
    if rest[0] in "#b":
        semi += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    midi = 12 * (int(rest) + 1) + semi
    return 440.0 * 2 ** ((midi - 69) / 12)


def _t(sec: float) -> np.ndarray:
    return np.arange(int(sec * SR)) / SR


def _noise(sec: float, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).uniform(-1, 1, int(sec * SR))


def _smooth(x: np.ndarray, width: int) -> np.ndarray:
    return np.convolve(x, np.ones(width) / width, mode="same")


def _release(n: int, sec: float) -> np.ndarray:
    return np.clip((n - np.arange(n)) / max(1, sec * SR), 0, 1)


def _place(track: np.ndarray, t: float, clip: np.ndarray, amp: float = 1.0) -> None:
    i = int(t * SR)
    if i >= len(track) or i < 0:
        return
    end = min(len(track), i + len(clip))
    track[i:end] += clip[: end - i] * amp


# ── instruments ─────────────────────────────────────────────────────────────


@lru_cache(maxsize=512)
def pizz(f: float, sec: float = 0.3, damp: float = 0.994) -> np.ndarray:
    """Plucked string (Karplus-Strong), computed one period at a time."""
    n, p = int(sec * SR), max(2, int(round(SR / f - 0.5)))
    out = np.zeros(n + 2 * p)
    out[:p] = _smooth(np.random.default_rng(int(f * 10)).uniform(-1, 1, p), 3)
    k = p
    while k < n:
        prev = out[k - p:k]
        prev2 = out[k - p - 1:k - 1] if k - p - 1 >= 0 else np.concatenate(([0.0], out[:p - 1]))
        out[k:k + p] = damp * 0.5 * (prev + prev2)
        k += p
    return out[:n] * _release(n, 0.03) * 0.8


@lru_cache(maxsize=256)
def brass(f: float, sec: float, bright: float = 1.0, vib: float = 0.004) -> np.ndarray:
    """Horn section: upper partials bloom after the lower ones, which gives the 'blat'."""
    t = _t(sec)
    att = np.minimum(1.0, t / 0.04)
    wobble = 1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1.0, t / 0.3)
    phase = 2 * np.pi * f * np.cumsum(wobble) / SR
    out = np.zeros(len(t))
    for h in range(1, 9):
        if f * h > 6000:
            break
        out += np.sin(h * phase) / h ** 1.1 * att ** (1 + 0.4 * h * (1.2 - bright))
    accent = 0.85 + 0.15 * np.exp(-t * 6)
    return out * accent * _release(len(t), 0.12) * 0.35


@lru_cache(maxsize=64)
def timpani(f: float = 87.3, sec: float = 1.4) -> np.ndarray:
    t = _t(sec)
    phase = 2 * np.pi * np.cumsum(f * (1 + 0.08 * np.exp(-t * 30))) / SR
    body = (np.sin(phase) + 0.5 * np.sin(1.5 * phase) + 0.25 * np.sin(1.99 * phase)) * np.exp(-t * 3.0)
    thump = _smooth(_noise(sec, 3), 20) * np.exp(-t * 40)
    return body * 0.6 + thump * 1.2


@lru_cache(maxsize=256)
def bell(f: float, sec: float = 1.2) -> np.ndarray:
    """Celesta / glockenspiel."""
    t = _t(sec)
    tone = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)
            + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 12))
    return tone * np.exp(-t * 3.5) * np.minimum(1.0, t / 0.003) * 0.5


def pad(freqs: tuple[float, ...], sec: float, attack: float = 0.6, trem: float = 0.0) -> np.ndarray:
    """Soft string pad, three detuned voices per note; trem = tremolo rate in Hz."""
    t = _t(sec)
    out = np.zeros(len(t))
    for f in freqs:
        for d in (-0.003, 0.0, 0.004):
            ph = 2 * np.pi * f * (1 + d) * t
            for h in range(1, 6):
                out += np.sin(h * ph) / h * 0.55 ** (h - 1)
    env = np.minimum(1.0, t / attack) * _release(len(t), 0.4)
    if trem:
        env = env * (0.55 + 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * trem * t)))
    return out * env / (3 * len(freqs))


@lru_cache(maxsize=8)
def tick() -> np.ndarray:
    """Woodblock."""
    t = _t(0.08)
    return (np.sin(2 * np.pi * 1700 * t) * np.exp(-t * 60) + _noise(0.08, 5) * np.exp(-t * 300) * 0.3) * 0.5


@lru_cache(maxsize=16)
def tom(f: float) -> np.ndarray:
    t = _t(0.35)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 25))) / SR) * np.exp(-t * 12) * 0.7


@lru_cache(maxsize=4)
def crash(sec: float = 1.4) -> np.ndarray:
    x = _noise(sec, 7)
    hiss = x - _smooth(x, 4)  # crude high-pass
    t = _t(sec)
    return hiss * np.exp(-t * 3.2) * np.minimum(1.0, t / 0.002) * 0.6


# ── cue styles: each returns `sec` seconds of music ─────────────────────────


def _grid(sec: float, step: float, pattern: list, play: Callable[[str], np.ndarray],
          amp: float = 1.0, track: np.ndarray | None = None, offset: float = 0.0) -> np.ndarray:
    """Loop a pattern of notes (None = rest) on a fixed step until sec runs out."""
    out = np.zeros(int((sec + 2) * SR)) if track is None else track
    i, t = 0, offset
    while t < sec:
        note = pattern[i % len(pattern)]
        if note:
            _place(out, t, play(note), amp)
        i, t = i + 1, t + step
    return out


def mystery(sec: float) -> np.ndarray:
    """Low drone with a slow pulse; sparse, slightly wrong celesta notes on top."""
    out = np.zeros(int((sec + 2) * SR))
    _place(out, 0.0, pad((hz("D2"), hz("A2")), sec + 0.4, attack=0.8, trem=0.35), 1.6)
    _place(out, 0.0, timpani(hz("D2"), 2.0), 0.35)
    rng = np.random.default_rng(4)
    notes = ["D5", "F5", "G#5", "A5", "C#6", None]
    t = 0.35
    while t < sec - 0.2:
        note = notes[rng.integers(len(notes))]
        if note:
            _place(out, t, bell(hz(note), 1.4), 0.45)
        t += 0.55
    return out


def sneaky(sec: float, bpm: float = 120) -> np.ndarray:
    """Tiptoe pizzicato in E minor: walking bass, chromatic creep on the offbeats."""
    step = 60 / bpm / 2
    bass = ["E2", None, "B1", None, "E2", None, "B1", None, "C2", None, "G1", None, "B1", None, "D#2", None]
    tune = [None, "E4", None, "G4", None, "A4", "A#4", "B4", None, "B4", None, "A4", None, "G4", "F#4", "D#4"]
    out = _grid(sec, step, bass, lambda n: pizz(hz(n), 0.32), 1.0)
    _grid(sec, step, tune, lambda n: pizz(hz(n), 0.16, 0.99), 0.7, out)
    _grid(sec, step * 8, [None, "x"], lambda n: tick(), 0.25, out, offset=step * 2)
    return out


def bouncy(sec: float, bpm: float = 132) -> np.ndarray:
    """Sitcom oom-pah in C: bass on 1 and 3, chord on 2 and 4, bright tune doubled on bells."""
    beat = 60 / bpm
    roots = [("C2", "G2", ("C4", "E4", "G4")), ("F2", "C3", ("F4", "A4", "C5")),
             ("G2", "D3", ("D4", "G4", "B4")), ("C2", "G2", ("C4", "E4", "G4"))]
    tune = ["E5", None, "G5", None, "E5", "D5", "C5", None, "F5", None, "A5", None, "F5", "E5", "D5", None,
            "D5", None, "G5", None, "F5", "E5", "D5", "B4", "C5", None, "E5", None, "C5", None, None, None]
    out = np.zeros(int((sec + 2) * SR))
    bar, t = 0, 0.0
    while t < sec:
        root, fifth, chord = roots[bar % 4]
        _place(out, t, pizz(hz(root), 0.35), 1.0)
        _place(out, t + 2 * beat, pizz(hz(fifth), 0.35), 0.9)
        for off in (beat, 3 * beat):
            for note in chord:
                _place(out, t + off, pizz(hz(note), 0.18, 0.99), 0.35)
        bar, t = bar + 1, t + 4 * beat
    _grid(sec, beat / 2, tune, lambda n: pizz(hz(n), 0.2, 0.992), 0.55, out)
    _grid(sec, beat / 2, tune, lambda n: bell(hz(n), 0.5), 0.25, out)
    return out


def tension(sec: float, bpm: float = 150) -> np.ndarray:
    """Pulsing low pizzicato that climbs a semitone a bar over a trembling tritone; grows."""
    step = 60 / bpm / 2
    out = np.zeros(int((sec + 2) * SR))
    i, t = 0, 0.0
    while t < sec:
        rise = 2 ** ((i // 8) / 12)
        _place(out, t, pizz(round(hz("D2") * rise, 2), 0.2), 0.9 if i % 2 == 0 else 0.55)
        i, t = i + 1, t + step
    _place(out, 0.0, pad((hz("D3"), hz("G#3")), sec + 0.3, attack=0.3, trem=9.0), 0.9)
    return out * np.concatenate([np.linspace(0.45, 1.0, int(sec * SR)), np.ones(len(out) - int(sec * SR))])


def heroic(sec: float) -> np.ndarray:
    """Brass fanfare: triplet pickup, then I - bVII - IV - I with timpani and a cymbal."""
    out = np.zeros(int((sec + 2) * SR))
    for k in range(3):
        _place(out, k * 0.12, brass(hz("G3"), 0.11), 0.8)
    plan = [(0.36, 0.95, ("C3", "C4", "E4", "G4")), (1.3, 0.55, ("Bb2", "Bb3", "D4", "F4")),
            (1.85, 0.5, ("F2", "F3", "A3", "C4")), (2.35, max(0.6, sec - 2.35), ("C3", "C4", "E4", "G4", "C5"))]
    for at, length, chord in plan:
        if at >= sec:
            break
        for note in chord:
            _place(out, at, brass(hz(note), round(length, 3)), 0.55)
        _place(out, at, timpani(hz("C2") if chord[0][0] == "C" else hz("F2"), 1.2), 0.6)
    _place(out, 0.36, crash(1.4), 0.4)
    return out


STYLES: dict[str, Callable[[float], np.ndarray]] = {
    "mystery": mystery, "sneaky": sneaky, "bouncy": bouncy, "tension": tension, "heroic": heroic,
}

# ── stings ──────────────────────────────────────────────────────────────────


def reveal() -> np.ndarray:
    """'Dun, dun, DUNNN': two low minor stabs, then a long diminished chord."""
    out = np.zeros(int(2.6 * SR))
    for at, length, chord in ((0.0, 0.22, ("D2", "D3", "F3", "A3")), (0.3, 0.22, ("D2", "D3", "F3", "A3")),
                              (0.62, 1.5, ("C#2", "C#3", "E3", "G3"))):
        for note in chord:
            _place(out, at, brass(hz(note), length, 0.8), 0.6)
        _place(out, at, timpani(hz("D2") if at < 0.6 else hz("C#2"), 1.4), 0.8)
    return out


def hit() -> np.ndarray:
    """Orchestra stab with timpani and cymbal."""
    out = np.zeros(int(1.6 * SR))
    for note in ("C3", "G3", "C4", "E4", "G4", "C5"):
        _place(out, 0.0, brass(hz(note), 0.32), 0.5)
    _place(out, 0.0, timpani(hz("C2"), 1.2), 0.9)
    _place(out, 0.0, crash(1.4), 0.5)
    return out


def comic_drop() -> np.ndarray:
    """Sad muted trombone: three falling notes and a long wobbling last one."""
    out = np.zeros(int(3.0 * SR))
    for at, length, note in ((0.0, 0.38, "G3"), (0.42, 0.38, "F#3"), (0.84, 0.38, "F3"), (1.26, 1.4, "E3")):
        x = brass(hz(note), length, 0.55, 0.015 if length > 1 else 0.003).copy()
        tt = _t(length)
        x *= 0.5 + 0.5 * np.sin(np.pi * np.minimum(1.0, tt / min(length, 0.4)))  # 'wah' of the mute
        _place(out, at, x, 1.0)
    return out


def rimshot() -> np.ndarray:
    """Ba-dum-tss."""
    out = np.zeros(int(1.8 * SR))
    _place(out, 0.0, tom(220), 0.9)
    _place(out, 0.16, tom(150), 0.9)
    _place(out, 0.34, tom(60), 0.8)
    _place(out, 0.34, crash(1.4), 0.9)
    return out


def boing() -> np.ndarray:
    t = _t(0.7)
    f = 160 * (1 + 0.6 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 0.5 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * np.minimum(1.0, t / 0.005)


def riser() -> np.ndarray:
    """0.8 s whoosh-up: start it 0.8 s before the hit it leads into."""
    sec = 0.8
    t = _t(sec)
    x = _noise(sec, 9)
    mix = t / sec
    air = _smooth(x, 30) * (1 - mix) + (x - _smooth(x, 6)) * mix
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 1200 * mix ** 2) / SR) * 0.3
    return (air + sweep) * mix ** 2


def crickets() -> np.ndarray:
    """Awkward-silence crickets: 3.2 s of chirps (three pulses each), for the joke that died."""
    out = np.zeros(int(3.4 * SR))
    t = _t(0.12)
    chirp = np.sin(2 * np.pi * 4300 * t) * (0.5 - 0.5 * np.cos(2 * np.pi * 25 * t)) * np.sin(np.pi * t / 0.12)
    for k, at in enumerate(np.arange(0.0, 3.2, 0.62)):
        _place(out, at, chirp, 1.0 if k % 2 == 0 else 0.7)
        _place(out, at + 0.31, chirp, 0.35)  # a second cricket further away
    return out


def button() -> np.ndarray:
    """Little closing 'ta-da' to end the film on."""
    out = np.zeros(int(1.6 * SR))
    _place(out, 0.0, pizz(hz("G4"), 0.15, 0.99), 0.8)
    _place(out, 0.0, bell(hz("G5"), 0.4), 0.4)
    for note in ("C3", "C4", "E4", "G4", "C5"):
        _place(out, 0.18, brass(hz(note), 0.55), 0.5)
    _place(out, 0.18, pizz(hz("C2"), 0.5), 1.0)
    _place(out, 0.18, bell(hz("C6"), 1.0), 0.4)
    return out


STINGS: dict[str, Callable[[], np.ndarray]] = {
    "reveal": reveal, "hit": hit, "comic_drop": comic_drop, "rimshot": rimshot,
    "boing": boing, "riser": riser, "button": button, "crickets": crickets,
}


# ── putting it together ─────────────────────────────────────────────────────


def _norm(x: np.ndarray) -> np.ndarray:
    peak = float(np.abs(x).max(initial=0.0))
    return x * (PEAK / peak) if peak > 0 else x


def _norm_cue(x: np.ndarray) -> np.ndarray:
    """Plucked styles are sparse and a drone is dense: match them by RMS, not by peak."""
    rms = float(np.sqrt(np.mean(x ** 2))) if len(x) else 0.0
    if rms == 0:
        return x
    gain = min(CUE_RMS / rms, CUE_PEAK / float(np.abs(x).max()))
    return x * gain


def render(score: list[Cue | Sting], duration: float) -> tuple[np.ndarray, np.ndarray]:
    """Returns (bed, stings) as two tracks: the mixer ducks the bed, not the stings."""
    n = int((duration + 2) * SR)
    bed, hits = np.zeros(n), np.zeros(n)
    for item in score:
        if isinstance(item, Cue):
            if item.style not in STYLES:
                raise ValueError(f"Không có kiểu nhạc '{item.style}'. Có sẵn: {sorted(STYLES)}")
            sec = item.t1 - item.t0
            if sec <= 0:
                raise ValueError(f"Cue {item.style} kết thúc trước khi bắt đầu: {item.t0} → {item.t1}")
            x = _norm_cue(STYLES[item.style](sec)[: int(sec * SR)])
            m = len(x)
            env = np.minimum(1.0, np.arange(m) / (FADE_IN * SR)) * np.minimum(1.0, (m - np.arange(m)) / (FADE_OUT * SR))
            _place(bed, item.t0, x * env, item.level)
        elif isinstance(item, Sting):
            if item.name not in STINGS:
                raise ValueError(f"Không có tiếng nhấn '{item.name}'. Có sẵn: {sorted(STINGS)}")
            _place(hits, item.t, _norm(STINGS[item.name]()), item.level)
        else:
            raise TypeError(f"score chỉ nhận Cue hoặc Sting, không nhận {type(item).__name__}")
    return bed, hits


__all__ = ["Cue", "Sting", "STYLES", "STINGS", "render", "hz", "pizz", "brass", "bell", "timpani"]
