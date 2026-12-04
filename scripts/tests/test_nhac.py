"""Score: music cues that follow the story and stings on the punchlines.

Run from scripts/:  DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python3 -m pytest tests -q
"""

from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from chibi import audio  # noqa: E402
from chibi import nhac  # noqa: E402
from chibi.nhac import Cue, Sting  # noqa: E402

SR = audio.SR


def _rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x ** 2)))


@pytest.mark.unit
def test_note_names_give_concert_pitch() -> None:
    assert nhac.hz("A4") == pytest.approx(440.0)
    assert nhac.hz("C4") == pytest.approx(261.63, abs=0.01)
    assert nhac.hz("Bb2") == pytest.approx(nhac.hz("A#2"))


@pytest.mark.unit
@pytest.mark.parametrize("style", sorted(nhac.STYLES))
def test_every_style_fills_its_length_with_sound(style: str) -> None:
    x = nhac.STYLES[style](3.0)
    assert len(x) >= 3 * SR and np.isfinite(x).all()
    for second in range(3):  # no dead second inside a cue
        assert np.abs(x[second * SR:(second + 1) * SR]).max() > 0.01, f"{style} silent in second {second}"


@pytest.mark.unit
@pytest.mark.parametrize("name", sorted(nhac.STINGS))
def test_every_sting_makes_sound(name: str) -> None:
    x = nhac.STINGS[name]()
    assert np.isfinite(x).all() and np.abs(x).max() > 0.05


@pytest.mark.unit
def test_cues_are_matched_by_loudness_and_silent_outside() -> None:
    bed, hits = nhac.render([Cue(0.5, 2.5, "mystery"), Cue(3.0, 5.0, "bouncy")], 6.0)
    a, b = _rms(bed[int(0.8 * SR):int(2.2 * SR)]), _rms(bed[int(3.3 * SR):int(4.7 * SR)])
    assert abs(20 * np.log10(a / b)) < 3, "a drone and a pluck tune should sit at the same loudness"
    assert np.abs(bed[int(2.8 * SR):int(2.95 * SR)]).max() == 0.0, "nothing between cues"
    assert np.abs(hits).max() == 0.0


@pytest.mark.unit
def test_unknown_names_are_refused() -> None:
    with pytest.raises(ValueError, match="kiểu nhạc"):
        nhac.render([Cue(0.0, 1.0, "polka")], 2.0)
    with pytest.raises(ValueError, match="tiếng nhấn"):
        nhac.render([Sting(0.0, "airhorn")], 2.0)
    with pytest.raises(ValueError):
        nhac.render([Cue(2.0, 1.0, "sneaky")], 3.0)


@pytest.mark.unit
def test_mix_ducks_cues_under_voice_but_not_stings(tmp_path: Path) -> None:
    sr = SR
    t = np.arange(int(1.0 * sr)) / sr
    line = tmp_path / "line.wav"
    with wave.open(str(line), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.sin(2 * np.pi * 220 * t) * 0.3 * 32767).astype(np.int16).tobytes())

    def music_only(score: list) -> np.ndarray:
        out = audio.mix([], 6.0, tmp_path / "m.wav", voices=[(2.0, str(line), 0.0)], music=0.4, score=score)
        with wave.open(str(out)) as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2)[:, 0] / 32768

    bed = music_only([Cue(0.0, 6.0, "sneaky")])
    assert _rms(bed[int(2.3 * sr):int(2.8 * sr)]) < 0.6 * _rms(bed[int(0.5 * sr):int(1.5 * sr)])
    sting = music_only([Sting(2.2, "hit")])
    assert np.abs(sting[int(2.2 * sr):int(2.5 * sr)]).max() > 0.1, "stings play at full level"
