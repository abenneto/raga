"""调性估计的测试。"""

from __future__ import annotations

import numpy as np

from raga import key, theory


def _chord_signal(midis, sr, duration=2.0):
    t = np.arange(int(duration * sr), dtype=np.float64) / sr
    sig = np.zeros_like(t)
    for m in midis:
        sig += np.sin(2.0 * np.pi * float(theory.midi_to_hz(m)) * t)
    return sig / len(midis)


def test_key_result_name() -> None:
    res = key.KeyResult(tonic=0, mode="major", score=0.9)
    assert res.name == "C major"
    assert key.KeyResult(tonic=9, mode="minor", score=0.8).name == "A minor"


def test_c_major_scale_detects_c_major(sample_rate) -> None:
    # C 大调音阶（C4..B4）叠加，主音应为 C，调式为大调。
    scale = [60, 62, 64, 65, 67, 69, 71]
    sig = _chord_signal(scale, sample_rate, duration=2.0)
    res = key.estimate_key(sig, sample_rate)
    assert res.tonic == 0
    assert res.mode == "major"


def test_key_from_chroma_prefers_strong_tonic() -> None:
    # 只在 C、E、G 上有能量，最接近 C 大调主和弦。
    vec = np.zeros(12)
    vec[[0, 4, 7]] = 1.0
    res = key.key_from_chroma(vec)
    assert res.tonic == 0
    assert -1.0 <= res.score <= 1.0
