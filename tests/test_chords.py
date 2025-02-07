"""和弦识别的测试。"""

from __future__ import annotations

import numpy as np

from raga import theory
from raga.chords import recognize_chords
from raga.chords.recognize import label_frames, smooth_labels
from raga.chords.templates import chord_templates


def _chord_audio(midis, sr, duration=2.0):
    t = np.arange(int(duration * sr), dtype=np.float64) / sr
    sig = np.zeros_like(t)
    for m in midis:
        sig += np.sin(2.0 * np.pi * float(theory.midi_to_hz(m)) * t)
    return sig / len(midis)


def test_templates_shape() -> None:
    labels, mat = chord_templates()
    assert mat.shape[1] == 12
    assert len(labels) == mat.shape[0]
    # 每个模板都是单位向量。
    norms = np.linalg.norm(mat, axis=1)
    assert np.allclose(norms, 1.0)


def test_c_major_triad_recognized(sample_rate) -> None:
    # C-E-G = C 大三和弦。
    sig = _chord_audio([60, 64, 67], sample_rate, duration=2.0)
    segments = recognize_chords(sig, sample_rate)
    assert segments
    dominant = max(segments, key=lambda s: s.duration)
    assert dominant.label == "C"


def test_a_minor_triad_recognized(sample_rate) -> None:
    # A-C-E = A 小三和弦。
    sig = _chord_audio([57, 60, 64], sample_rate, duration=2.0)
    segments = recognize_chords(sig, sample_rate)
    dominant = max(segments, key=lambda s: s.duration)
    assert dominant.label == "Am"


def test_smooth_labels_removes_singleton() -> None:
    noisy = ["C", "C", "G", "C", "C"]
    assert smooth_labels(noisy, window=3) == ["C", "C", "C", "C", "C"]


def test_label_frames_marks_silence_as_n() -> None:
    chroma = np.zeros((4, 12))
    assert label_frames(chroma) == ["N", "N", "N", "N"]
