"""调性（key）估计。

采用经典的 Krumhansl–Schmuckler 相关法：把整段的平均色度向量与 24 个大小调模板做相关，
取相关系数最高者作为调性判断。
"""

from __future__ import annotations

import numpy as np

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
