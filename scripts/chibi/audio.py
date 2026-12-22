"""Procedural SFX, synthesised with numpy: no downloads, no attribution needed.

Swap any of them for a recorded file by putting `<name>.wav` in a folder and
passing --sfx-dir to dung_canh.py (recorded sounds may need credits: so-loi.md #6).
"""

from __future__ import annotations

import subprocess
import wave
from functools import lru_cache, partial
from pathlib import Path

import numpy as np

SR = 48000
STING_BOOST = 1.6  # stings sit in silence, so they play a bit above the bed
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


def laser() -> np.ndarray:
    sec = 0.45
    t = _t(sec)
    tone = np.sin(2 * np.pi * np.cumsum(np.linspace(1600, 400, len(t))) / SR)
    buzz = np.sign(np.sin(2 * np.pi * 90 * t)) * 0.25
    return (tone * 0.5 + buzz * 0.4) * _env(len(t), 0.005, 1.6)


def charge() -> np.ndarray:
    sec = 0.4
    t = _t(sec)
    return np.sin(2 * np.pi * np.cumsum(np.linspace(200, 1200, len(t))) / SR) * (t / sec) * 0.35


def zap() -> np.ndarray:
    sec = 0.45
    t = _t(sec)
    crackle = _lowpass(_noise(sec), 2) * (np.sin(2 * np.pi * 60 * t) > 0.2)
    return (crackle * 0.7 + np.sign(np.sin(2 * np.pi * 120 * t)) * 0.15) * _env(len(t), 0.003, 1.2)


def clang() -> np.ndarray:
    sec = 0.9
    t = _t(sec)
    ring = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((620, 0.5), (1310, 0.3), (2090, 0.2), (2870, 0.1)))
    hit = np.pad(punch(), (0, max(0, len(t) - len(punch()))))[: len(t)]
    return ring * _env(len(t), 0.001, 3) * 0.8 + hit * 0.6


def thwip() -> np.ndarray:
    sec = 0.18
    x = _lowpass(_noise(sec), 3)
    return x * np.linspace(1, 0, len(x)) ** 2 * 1.2 + _sweep(1800, 600, sec) * 0.15 * _env(len(x), 0.002, 2)


def snap() -> np.ndarray:
    sec = 1.2
    click = _lowpass(_noise(0.03), 2) * _env(int(0.03 * SR), 0.0005, 6) * 1.5
    tail = _lowpass(_noise(sec), 60) * _env(int(sec * SR), 0.05, 2) * 0.6
    out = tail.copy()
    out[: len(click)] += click
    return out


def magic() -> np.ndarray:
    sec = 0.9
    t = _t(sec)
    chord = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 5 * t) * 0.6) for f in (523, 659, 784, 1046))
    return chord / 4 * _env(len(t), 0.08, 1.4) * 0.5


def portal() -> np.ndarray:
    """Sling-ring portal: a soft rising whoom with a quiet sparkle on top. No white-noise
    fizz: a bright hiss at this length is painful (so-loi #27)."""
    sec = 0.8
    t = _t(sec)
    whoom = np.sin(2 * np.pi * np.cumsum(np.linspace(90, 240, len(t))) / SR)
    air = _lowpass(_lowpass(_noise(sec), 60), 30) * 4
    sparkle = sum(np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * 7 * t)) for f in (660, 880, 990)) / 3
    sparkle *= np.clip((t - 0.15) / 0.2, 0, 1) * np.exp(-np.clip(t - 0.35, 0, None) * 5)
    return (whoom * 0.32 + air * 0.12 + sparkle * 0.07) * np.sin(np.pi * t / sec)


def rumble() -> np.ndarray:
    sec = 1.2
    return _lowpass(_lowpass(_noise(sec), 150), 80) * _env(int(sec * SR), 0.02, 1.8) * 14


def crumble() -> np.ndarray:
    sec = 1.2
    return _lowpass(_noise(sec), 10) * _env(int(sec * SR), 0.2, 1.5) * 0.7


def whip() -> np.ndarray:
    """Lasso / whip crack: a swish that ends in a sharp snap."""
    sec = 0.35
    t = _t(sec)
    swish = _lowpass(_noise(sec), 6) * np.sin(np.pi * np.clip(t / 0.28, 0, 1)) * 0.5
    crack = np.zeros(len(t))
    i = int(0.26 * SR)
    burst = _noise(0.03) * _env(int(0.03 * SR), 0.0005, 3)
    crack[i:i + len(burst)] = burst[: len(crack) - i]
    return swish + crack * 1.1


def heat() -> np.ndarray:
    """Heat vision: low sizzling hum."""
    sec = 0.9
    t = _t(sec)
    hum = np.sin(2 * np.pi * 110 * t) * 0.3 + np.sin(2 * np.pi * 220 * t + np.sin(2 * np.pi * 7 * t)) * 0.2
    sizzle = _lowpass(_noise(sec), 2) * 0.25
    return (hum + sizzle) * np.minimum(1, t / 0.05) * np.minimum(1, (sec - t) / 0.2)


def step() -> np.ndarray:
    """One soft footstep (running = several in a row)."""
    sec = 0.12
    return _lowpass(_noise(sec), 30) * _env(int(sec * SR), 0.002, 4) * 1.6


def scribble() -> np.ndarray:
    """Marker on glossy paper: two quick squeaky strokes."""
    sec = 0.4
    t = _t(sec)
    strokes = (np.sin(2 * np.pi * 2.5 * t / sec * 2) > 0).astype(float) * np.minimum(1, (sec - t) / 0.05)
    return _lowpass(_noise(sec), 3) * strokes * 0.35


def fart() -> np.ndarray:
    """Long, wet-ish raspberry that squeaks up at the end."""
    sec = 1.1
    t = _t(sec)
    wobble = _lowpass(_RNG.uniform(-1, 1, len(t)), 800) * 40
    f = 95 + 18 * np.sin(2 * np.pi * 3.5 * t) + wobble + 110 * np.clip((t - 0.75) / 0.35, 0, 1) ** 2
    ph = 2 * np.pi * np.cumsum(f) / SR
    rasp = np.sign(np.sin(ph)) * np.abs(np.sin(ph)) ** 0.25
    flutter = 0.65 + 0.35 * np.sin(2 * np.pi * 21 * t + 2 * np.sin(2 * np.pi * 2 * t))
    body = _lowpass(rasp * flutter + _noise(sec) * 0.25, 10)
    return body * np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.08) * 0.75


def fart_big() -> np.ndarray:
    """Thunder-class: deep stuttering blasts over a low rumble."""
    sec = 1.9
    t = _t(sec)
    f = 58 + 10 * np.sin(2 * np.pi * 1.7 * t) + _lowpass(_RNG.uniform(-1, 1, len(t)), 600) * 25
    ph = 2 * np.pi * np.cumsum(f) / SR
    rasp = np.sign(np.sin(ph)) * np.abs(np.sin(ph)) ** 0.2
    gate = np.clip(np.sin(2 * np.pi * 4.5 * t) * 3 + 1.5, 0.15, 1.0)        # brap-brap-brap
    body = _lowpass(rasp * gate + _noise(sec) * 0.35, 14)
    tail = _lowpass(_lowpass(_noise(sec), 150), 80) * 10
    return (body * 0.9 + tail) * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.4)


def gurgle() -> np.ndarray:
    """Stomach growl (1.3 s): a low groan that wobbles and rises, with bubbly pops.
    Dark and soft like the other long sounds (so-loi #27)."""
    sec = 1.3
    t = _t(sec)
    f = 75 + 22 * np.sin(2 * np.pi * 2.3 * t) + 45 * t / sec
    ph = 2 * np.pi * np.cumsum(f) / SR
    groan = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
    bubbly = 0.45 + 0.55 * np.abs(np.sin(2 * np.pi * 5.5 * t + 2 * np.sin(2 * np.pi * 1.1 * t)))
    body = groan * bubbly * 0.32
    rng = np.random.default_rng(11)
    for t0 in np.sort(rng.uniform(0.15, sec - 0.2, 6)):
        d = _t(0.07)
        blip = np.sin(2 * np.pi * np.cumsum(rng.uniform(160, 320) + 500 * d) / SR) * np.exp(-d * 45) * 0.18
        i0 = int(t0 * SR)
        body[i0:i0 + len(blip)] += blip[: len(body) - i0]
    return body * np.minimum(1, t / 0.1) * np.minimum(1, (sec - t) / 0.3)


def bleep() -> np.ndarray:
    """TV censor tone (1 kHz). To cover a word inside a voice clip use bleep_span()."""
    sec = 0.45
    t = _t(sec)
    return np.sin(2 * np.pi * 1000 * t) * 0.4 * np.minimum(1, t / 0.005) * np.minimum(1, (sec - t) / 0.005)


def ding() -> np.ndarray:
    """Elevator chime: two bell tones, high then low."""
    def bell(f: float, sec: float) -> np.ndarray:
        t = _t(sec)
        return sum(a * np.sin(2 * np.pi * f * m * t) for m, a in ((1, 1), (2.76, 0.3), (5.4, 0.12))) * \
            np.exp(-t * 3.5) * np.minimum(1, t / 0.003)
    out = np.concatenate([bell(1318.5, 0.32), bell(1046.5, 1.0)])
    return out * 0.3


def pee() -> np.ndarray:
    """A soft trickle into water (2.6 s): low band of noise with a gurgle and little bubble
    blips. Kept dark and quiet: the old bright hiss at voice level hurt (so-loi #27)."""
    sec = 2.6
    t = _t(sec)
    x = _noise(sec)
    lo = _lowpass(_lowpass(x, 22), 22)                               # box filters leak highs: run twice
    band = lo - _lowpass(_lowpass(lo, 90), 90)                      # roughly 300-1500 Hz
    gurgle = 0.7 + 0.3 * np.sin(2 * np.pi * 5 * t + np.sin(2 * np.pi * 1.3 * t))
    body = band * gurgle * 2.4
    rng = np.random.default_rng(7)
    for t0 in np.sort(rng.uniform(0.1, sec - 0.3, 14)):
        d = _t(0.05)
        f0 = rng.uniform(380, 720)
        blip = np.sin(2 * np.pi * np.cumsum(f0 + 900 * d) / SR) * np.exp(-d * 70) * 0.08
        i0 = int(t0 * SR)
        body[i0:i0 + len(blip)] += blip[: len(body) - i0]
    return body * np.minimum(1, t / 0.2) * np.minimum(1, (sec - t) / 0.5)


def drip() -> np.ndarray:
    """Water drops plinking one after another: short rising blips (1.2 s)."""
    sec = 1.2
    out = np.zeros(int(SR * sec))
    for i, (t0, f0) in enumerate(((0.0, 900), (0.3, 1100), (0.52, 1000), (0.85, 1250))):
        d = _t(0.09)
        blip = np.sin(2 * np.pi * np.cumsum(f0 + 2500 * d) / SR) * np.exp(-d * 40) * 0.45
        i0 = int(t0 * SR)
        out[i0:i0 + len(blip)] += blip[: len(out) - i0]
    return out


def bleep_span(clip: np.ndarray, t0: float, t1: float, sr: int = SR, level: float = 0.35) -> np.ndarray:
    """A copy of `clip` with t0..t1 (seconds) replaced by the censor tone: bleep a swear word.
    Find the word's times by ear or with a local word-timestamp transcriber."""
    if not 0 <= t0 < t1:
        raise ValueError(f"bleep_span: cần 0 <= t0 < t1, nhận {t0}, {t1}")
    i0, i1 = int(t0 * sr), min(len(clip), int(t1 * sr))
    t = np.arange(i1 - i0) / sr
    ramp = np.minimum(1, np.minimum(t, t[-1] - t) / 0.005) if len(t) else t
    out = clip.astype(float).copy()
    out[i0:i1] = np.sin(2 * np.pi * 1000 * t) * level * ramp
    return out


TING_SCALE = (523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7, 1318.5, 1568.0, 2093.0)  # C major pentatonic


def ting(step: int) -> np.ndarray:
    """Small metal ring landing on a pole; each `step` (0-9) is a note higher, so a run of
    them plays a rising scale. Registered as ting0 .. ting9."""
    t = _t(0.7)
    f = TING_SCALE[step]
    tone = sum(np.sin(2 * np.pi * f * k * t) * a * np.exp(-t * d)
               for k, a, d in ((1, 0.55, 6), (2.76, 0.22, 11), (5.4, 0.08, 20)))
    return tone * _env(len(t), 0.001, 1.0)


def jingle() -> np.ndarray:
    """A bunch of rings rattling on a pole (0.35 s)."""
    out = np.zeros(int(0.45 * SR))
    for i, step in enumerate((4, 7, 5, 8, 6)):
        clip, at = ting(step)[: int(0.2 * SR)] * 0.45, int(i * 0.055 * SR)
        out[at:at + len(clip)] += clip * np.linspace(1, 0, len(clip))
    return out


def cork(step: int) -> np.ndarray:
    """A mask popping off, like a cork; each `step` (0-7) is higher. Registered as cork0 .. cork7."""
    t = _t(0.16)
    f0 = 190 * 2 ** (step / 7)
    body = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.6 * np.clip(t / 0.05, 0, 1))) / SR) * np.exp(-t * 34)
    click = _lowpass(_noise(0.16), 6) * np.exp(-t * 160) * 0.5
    return (body + click * 0.6) * 1.3


def stretch() -> np.ndarray:
    """Rubber pulled tight for 2.2 s: a creak that climbs and shivers."""
    t = _t(2.2)
    u = t / t[-1]
    f = 110 + 330 * u ** 1.6 + 14 * np.sin(2 * np.pi * (5 + 9 * u) * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    grain = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * np.cumsum(16 + 26 * u) / SR))
    grain = np.convolve(grain, np.ones(200) / 200, mode="same")
    return (np.sin(ph) + 0.35 * np.sin(2 * ph)) * grain * (0.16 + 0.24 * u) * np.minimum(1, (t[-1] - t) / 0.03)


def boing() -> np.ndarray:
    """Rubber band let go: a low twang wobbling down."""
    t = _t(0.7)
    f = 150 + 90 * np.exp(-t * 5) * np.cos(2 * np.pi * 13 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.4 * np.sin(3 * ph)) * np.exp(-t * 5.5) * 0.7


def crickets() -> np.ndarray:
    """Awkward silence (1.7 s): three quiet double chirps."""
    out = np.zeros(int(1.7 * SR))
    for at in (0.05, 0.17, 0.65, 0.77, 1.25, 1.37):
        t = _t(0.09)
        chirp = np.sin(2 * np.pi * 3100 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 55 * t)) * np.sin(np.pi * t / t[-1])
        i = int(at * SR)
        out[i:i + len(chirp)] += chirp * 0.28
    return out


def kaching() -> np.ndarray:
    """Cash register: a click, then two bright bells."""
    out = np.zeros(int(0.9 * SR))
    click = _lowpass(_noise(0.05), 4) * _env(int(0.05 * SR), 0.001, 4)
    out[: len(click)] += click
    for at, step in ((0.08, 7), (0.17, 9)):
        clip, i = ting(step), int(at * SR)
        out[i:i + len(clip)] += clip * 0.8
    return out


SOUNDS = {f.__name__: f for f in (whoosh, punch, smash, thud, land, jump, poof, thunder, startle, pop,
                                   laser, charge, zap, clang, thwip, snap, magic, portal, rumble, crumble,
                                   whip, heat, step, scribble,
                                   fart, fart_big, bleep, ding, pee, drip, gurgle, jingle, kaching,
                                     stretch, boing, crickets)}
SOUNDS.update({f"ting{i}": partial(ting, i) for i in range(len(TING_SCALE))})
SOUNDS.update({f"cork{i}": partial(cork, i) for i in range(8)})


@lru_cache(maxsize=64)
def load_clip(path: str) -> np.ndarray:
    """Decode any audio file (mp3, wav, m4a...) to mono float at SR, via ffmpeg."""
    if not Path(path).exists():
        raise FileNotFoundError(f"Không thấy file âm thanh: {path}")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(float)


def clip_duration(path: str) -> float:
    return len(load_clip(path)) / SR


@lru_cache(maxsize=64)
def loudness_on_twos(path: str, fps: int = 24) -> tuple[float, ...]:
    """Loudness per held drawing (2 frames), normalised 0..1: drives the lip flap."""
    x = load_clip(path)
    win = int(SR * 2 / fps)
    rms = [float(np.sqrt(np.mean(x[i:i + win] ** 2))) for i in range(0, len(x), win)]
    peak = max(rms) or 1.0
    return tuple(r / peak for r in rms)


def music_bed(duration: float, bpm: float = 104.0, seed: int = 2) -> np.ndarray:
    """Light plucked loop (I-vi-IV-V) to sit under dialogue. Original, synthesised."""
    beat = 60 / bpm
    chords = ((261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7))
    track = np.zeros(int((duration + 2) * SR))
    rng = np.random.default_rng(seed)

    def pluck(f: float, sec: float, amp: float) -> np.ndarray:
        t = _t(sec)
        tone = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
        return tone * np.exp(-t * 6) * amp

    i, t = 0, 0.0
    while t < duration:
        chord = chords[(i // 8) % 4]
        note = chord[[0, 1, 2, 1][i % 4]] * (2 if i % 8 >= 4 else 1)
        clip = pluck(note, beat * 1.5, 0.22 + rng.uniform(-0.03, 0.03))
        if i % 4 == 0:  # bass on the downbeat
            clip = clip + pluck(chord[0] / 2, beat * 2, 0.35)[: len(clip)]
        a = int(t * SR)
        end = min(len(track), a + len(clip))
        track[a:end] += clip[: end - a]
        i += 1
        t += beat / 2
    fade = np.minimum(1, np.minimum(np.arange(len(track)) / (SR * 1.0),
                                    (int(duration * SR) - np.arange(len(track))) / (SR * 1.5)))
    return track * np.clip(fade, 0, 1)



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
        sfx_dir: Path | None = None, voices: list[tuple[float, str, float]] = (),
        music: float = 0.0, score: list = ()) -> Path:
    """Place each (time, name) sound on a timeline and write a 16-bit stereo wav.
    voices: (time, audio file, gain) dialogue clips. With voices, SFX drop to 60%
    and the music (music = its level, 0 = none) ducks to 40% under every line.
    score: chibi.nhac Cue/Sting list; without it the music is the plain music_bed loop.
    Stings are not ducked (they belong in the gaps between lines)."""
    track = np.zeros(int((duration + 2) * SR))
    sfx_gain = 0.6 if voices else 1.0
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
        track[i:end] += clip[: end - i] * sfx_gain
    duck = np.ones(len(track))
    for t, path, gain in voices:
        clip = load_clip(str(path)) * gain
        i = int(t * SR)
        end = min(len(track), i + len(clip))
        track[i:end] += clip[: end - i]
        duck[max(0, i - SR // 10):end + SR // 5] = 0.4
    if music > 0:
        duck = np.convolve(duck, np.ones(SR // 10) / (SR // 10), mode="same")  # soft duck edges
        if score:
            from .nhac import render as render_score
            bed, stings = render_score(list(score), duration)
            track += bed[: len(track)] * music * duck + stings[: len(track)] * music * STING_BOOST
        else:
            track += music_bed(duration)[: len(track)] * music * duck
    track = np.tanh(track * 1.2) * 0.8  # soft limiter
    track = track[: int(duration * SR)]
    pcm = (np.repeat(track[:, None], 2, axis=1) * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out
