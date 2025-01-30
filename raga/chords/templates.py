"""和弦模板：每种和弦类型在 12 维音级空间里的二值 / 加权指示向量。

模板以主音在 C（音级 0）上的形式定义，识别时再旋转到 12 个主音。这样只需维护每种“和弦
品质”的一份原型，就能覆盖全部 12 个根音。
"""

from __future__ import annotations

import numpy as np

from raga.theory import SEMITONES_PER_OCTAVE, pitch_class_name
from raga.utils import FloatArray

# 每种和弦品质的音程集合（相对根音的半音数）。
CHORD_INTERVALS: dict[str, tuple[int, ...]] = {
    "maj": (0, 4, 7),
    "min": (0, 3, 7),
    "maj7": (0, 4, 7, 11),
    "min7": (0, 3, 7, 10),
    "7": (0, 4, 7, 10),
    "dim": (0, 3, 6),
    "aug": (0, 4, 8),
    "sus4": (0, 5, 7),
    "sus2": (0, 2, 7),
}


def _template_from_intervals(intervals: tuple[int, ...]) -> FloatArray:
    """把音程集合转成归一化（单位 L2）的 12 维音级模板。"""
    vec = np.zeros(SEMITONES_PER_OCTAVE, dtype=np.float64)
    for semitone in intervals:
        vec[semitone % SEMITONES_PER_OCTAVE] = 1.0
    return vec / np.linalg.norm(vec)


def _root_label(root: int, quality: str) -> str:
    """拼出和弦名，如 ``0, "maj" -> "C"``、``2, "min7" -> "Dm7"``。"""
    root_name = pitch_class_name(root)
    suffix = {
        "maj": "",
        "min": "m",
        "maj7": "maj7",
        "min7": "m7",
        "7": "7",
        "dim": "dim",
        "aug": "aug",
        "sus4": "sus4",
        "sus2": "sus2",
    }[quality]
    return f"{root_name}{suffix}"


def chord_templates(
    qualities: tuple[str, ...] | None = None,
) -> tuple[list[str], FloatArray]:
    """构造全部（根音 × 品质）和弦模板。

    返回 ``(labels, matrix)``：``labels`` 是长度 ``N`` 的和弦名列表，``matrix`` 是形状
    ``(N, 12)`` 的模板矩阵，每行已单位化，可直接与归一化色度做点积当作相似度。默认覆盖
    :data:`CHORD_INTERVALS` 的全部品质。
    """
    names = list(qualities) if qualities is not None else list(CHORD_INTERVALS)
    labels: list[str] = []
    rows: list[FloatArray] = []
    for quality in names:
        base = CHORD_INTERVALS[quality]
        for root in range(SEMITONES_PER_OCTAVE):
            intervals = tuple(root + s for s in base)
            rows.append(_template_from_intervals(intervals))
            labels.append(_root_label(root, quality))
    return labels, np.vstack(rows)
