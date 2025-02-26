"""旋律音符切分的测试。"""

from __future__ import annotations

import numpy as np

from raga import melody, theory


def _tone(midi, sr, duration):
    t = np.arange(int(duration * sr), dtype=np.float64) / sr
    return 0.5 * np.sin(2.0 * np.pi * float(theory.midi_to_hz(midi)) * t)


def test_quantize_f0_marks_unvoiced() -> None:
    f0 = np.array([0.0, 440.0, 0.0])
    pitches = melody.quantize_f0(f0)
    assert pitches[0] == -1
    assert pitches[1] == theory.A4_MIDI
    assert pitches[2] == -1


def test_notes_from_pitches_merges_runs() -> None:
    # 10 帧 A4，接 5 帧休止，再 10 帧 C5。
    pitches = np.array([69] * 10 + [-1] * 5 + [72] * 10, dtype=np.int64)
    notes = melody.notes_from_pitches(pitches, hop_length=512, sample_rate=22050, min_duration=0.0)
    assert [n.pitch for n in notes] == [69, 72]
    assert notes[0].end <= notes[1].start


def test_extract_melody_two_notes(sample_rate) -> None:
    sig = np.concatenate([_tone(60, sample_rate, 0.5), _tone(67, sample_rate, 0.5)])
    notes = melody.extract_melody(sig, sample_rate)
    pitches = [n.pitch for n in notes]
    # 应识别出 C4 与 G4（允许边界处的偶发短音符）。
    assert 60 in pitches
    assert 67 in pitches


def test_short_notes_filtered() -> None:
    pitches = np.array([69, 72, 69, 69, 69, 69], dtype=np.int64)
    notes = melody.notes_from_pitches(pitches, hop_length=512, sample_rate=22050, min_duration=0.1)
    # 单帧的 72 时长过短，应被过滤。
    assert all(n.pitch != 72 for n in notes)
