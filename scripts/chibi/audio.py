"""Procedural SFX, synthesised with numpy: no downloads, no attribution needed.

Swap any of them for a recorded file by putting `<name>.wav` in a folder and
passing --sfx-dir to dung_canh.py (recorded sounds may need credits: so-loi.md #6).
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 48000
_RNG = np.random.default_rng(11)


def _t(sec: float) -> np.ndarray:
    return np.arange(int(sec * SR)) / SR


def _noise(sec: float) -> np.ndarray:
    return _RNG.uniform(-1, 1, int(sec * SR))


def _lowpass(x: np.ndarray, width: int) -> np.ndarray:
    k = np.ones(width) / width
    return np.convolve(x, k, mode="same")


def _env(n: int, attack: float, decay_pow: float = 2.0) -> np.ndarray:
    a = max(1, int(attack * SR))
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a)
    e[a:] = np.linspace(1, 0, n - a) ** decay_pow
    return e


def _sweep(f0: float, f1: float, sec: float) -> np.ndarray:
    f = np.linspace(f0, f1, int(sec * SR))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def whoosh() -> np.ndarray:
    sec = 0.35
    x = _noise(sec)
    lo, hi = _lowpass(x, 40), _lowpass(x, 6)
    mix = np.linspace(0, 1, len(x))
    return (lo * (1 - mix) + hi * mix) * np.sin(np.pi * _t(sec) / sec) ** 2 * 1.6


def punch() -> np.ndarray:
    sec = 0.22
    body = _sweep(140, 45, sec) * _env(int(sec * SR), 0.002, 3)
    click = _lowpass(_noise(sec), 3) * _env(int(sec * SR), 0.001, 12)
    return body * 0.9 + click * 0.5


def smash() -> np.ndarray:
    sec = 0.6
    body = _sweep(110, 35, sec) * _env(int(sec * SR), 0.002, 2.5)
    crunch = _lowpass(_noise(sec), 8) * _env(int(sec * SR), 0.001, 4)
    return body + crunch * 0.6


def thud() -> np.ndarray:
    sec = 0.3
    return (_sweep(90, 40, sec) * _env(int(sec * SR), 0.003, 3)
            + _lowpass(_noise(sec), 30) * _env(int(sec * SR), 0.002, 4) * 0.5)


def land() -> np.ndarray:
    return thud() * 0.8


def jump() -> np.ndarray:
    sec = 0.22
    t = _t(sec)
    f = np.linspace(260, 820, len(t)) * (1 + 0.04 * np.sin(2 * np.pi * 30 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.01, 1.5) * 0.5


def poof() -> np.ndarray:
    sec = 0.4
    return _lowpass(_noise(sec), 25) * _env(int(sec * SR), 0.01, 2.2) * 1.8


def thunder() -> np.ndarray:
    sec = 1.6
    crack = _lowpass(_noise(sec), 2) * _env(int(sec * SR), 0.001, 30)
    rumble = _lowpass(_lowpass(_noise(sec), 120), 60) * _env(int(sec * SR), 0.05, 1.5) * 12
    return crack * 0.7 + rumble


def startle() -> np.ndarray:
    return np.concatenate([_sweep(500, 1300, 0.1) * 0.4 * _env(int(0.1 * SR), 0.005, 1),
                           np.zeros(int(0.02 * SR))])


def pop() -> np.ndarray:
    sec = 0.06
    return _sweep(700, 1100, sec) * _env(int(sec * SR), 0.002, 2) * 0.4


SOUNDS = {f.__name__: f for f in (whoosh, punch, smash, thud, land, jump, poof, thunder, startle, pop)}


def _load_wav(p: Path) -> np.ndarray:
    with wave.open(str(p)) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
        if w.getframerate() != SR:
            idx = np.linspace(0, len(data) - 1, int(len(data) * SR / w.getframerate()))
            data = np.interp(idx, np.arange(len(data)), data)
    return data


def mix(events: list[tuple[float, str]], duration: float, out: Path,
        sfx_dir: Path | None = None) -> Path:
    """Place each (time, name) sound on a timeline and write a 16-bit stereo wav."""
    track = np.zeros(int((duration + 2) * SR))
    for t, name in events:
        custom = sfx_dir / f"{name}.wav" if sfx_dir else None
        if custom and custom.exists():
            clip = _load_wav(custom)
        elif name in SOUNDS:
            clip = SOUNDS[name]()
        else:
            raise ValueError(f"Không có âm thanh '{name}'. Có sẵn: {sorted(SOUNDS)}")
        i = int(t * SR)
        end = min(len(track), i + len(clip))
        track[i:end] += clip[: end - i]
    track = np.tanh(track * 1.2) * 0.8  # soft limiter
    track = track[: int(duration * SR)]
    pcm = (np.repeat(track[:, None], 2, axis=1) * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out
