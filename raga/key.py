"""调性（key）估计。

采用经典的 Krumhansl–Schmuckler 相关法：把整段的平均色度向量与 24 个大小调模板做相关，
取相关系数最高者作为调性判断。
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from raga.chroma import chromagram, mean_chroma
from raga.theory import SEMITONES_PER_OCTAVE, pitch_class_name
from raga.utils import FloatArray

# Krumhansl & Kessler (1982) 的调性感知权重（未归一化），分别对应大调与小调。
KRUMHANSL_MAJOR = np.array(
    [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88],
    dtype=np.float64,
)
KRUMHANSL_MINOR = np.array(
    [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17],
    dtype=np.float64,
)


def _rotate(profile: FloatArray, tonic: int) -> FloatArray:
    """把音级模板整体旋转到指定主音上。"""
    return np.roll(profile, tonic)


def _correlate(chroma_vec: FloatArray, profile: FloatArray) -> float:
    """两个 12 维向量的皮尔逊相关系数。"""
    a = chroma_vec - chroma_vec.mean()
    b = profile - profile.mean()
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


@dataclass(frozen=True)
class KeyResult:
    """一次调性估计的结果。

    ``tonic`` 为主音音级（0..11），``mode`` 为 ``"major"`` 或 ``"minor"``，``score`` 是
    与最佳模板的相关系数（越接近 1 越自信）。
    """

    tonic: int
    mode: str
    score: float

    @property
    def name(self) -> str:
        """人类可读的调名，如 ``"C major"`` / ``"A minor"``。"""
        return f"{pitch_class_name(self.tonic)} {self.mode}"


def key_from_chroma(chroma_vec: FloatArray) -> KeyResult:
    """在一个 12 维平均色度向量上评估 24 个大小调模板，返回最佳者。"""
    best = KeyResult(tonic=0, mode="major", score=-2.0)
    for tonic in range(SEMITONES_PER_OCTAVE):
        for mode, profile in (("major", KRUMHANSL_MAJOR), ("minor", KRUMHANSL_MINOR)):
            score = _correlate(chroma_vec, _rotate(profile, tonic))
            if score > best.score:
                best = KeyResult(tonic=tonic, mode=mode, score=score)
    return best


def estimate_key(
    signal: FloatArray,
    sample_rate: int,
    n_fft: int = 4096,
    hop_length: int = 1024,
) -> KeyResult:
    """从音频估计整体调性：先求平均色度，再做模板相关。"""
    chroma = chromagram(signal, sample_rate, n_fft=n_fft, hop_length=hop_length)
    return key_from_chroma(mean_chroma(chroma))
