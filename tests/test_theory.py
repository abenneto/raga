"""音高换算与音名解析的测试。"""

from __future__ import annotations

import numpy as np
import pytest

from raga import theory


def test_a4_is_reference() -> None:
    assert theory.hz_to_midi(440.0) == pytest.approx(69.0)
    assert theory.midi_to_hz(69) == pytest.approx(440.0)


def test_octave_doubles_frequency() -> None:
    assert theory.midi_to_hz(69 + 12) == pytest.approx(880.0)
    assert theory.hz_to_midi(220.0) == pytest.approx(57.0)


def test_hz_midi_roundtrip_vectorized() -> None:
    freqs = np.array([110.0, 261.63, 440.0, 1000.0])
    back = theory.midi_to_hz(theory.hz_to_midi(freqs))
    assert np.allclose(back, freqs, rtol=1e-4)


def test_cents_between() -> None:
    assert theory.cents_between(440.0, 440.0) == pytest.approx(0.0)
    # 一个半音约等于 100 音分。
    assert theory.cents_between(theory.midi_to_hz(61), theory.midi_to_hz(60)) == pytest.approx(
        100.0, abs=1e-6
    )


def test_note_name_roundtrip() -> None:
    # 采用升号拼写时，音名 -> MIDI -> 音名 应当稳定往返。
    for name in ["C4", "A4", "C#3", "G0", "F#6"]:
        assert theory.midi_to_note_name(theory.note_name_to_midi(name)) == name


def test_enharmonic_flats() -> None:
    assert theory.note_name_to_midi("Bb5") == theory.note_name_to_midi("A#5")
    assert theory.midi_to_note_name(82) == "A#5"
    assert theory.midi_to_note_name(82, use_flats=True) == "Bb5"


def test_middle_c_is_60() -> None:
    assert theory.note_name_to_midi("C4") == 60
    assert theory.midi_to_note_name(60) == "C4"
    assert theory.midi_to_note_name(61, use_flats=True) == "Db4"


def test_bad_note_name_raises() -> None:
    from raga.exceptions import InvalidParameterError

    with pytest.raises(InvalidParameterError):
        theory.note_name_to_midi("H2")
