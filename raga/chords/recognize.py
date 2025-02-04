"""帧级和弦识别与分段。

把逐帧色度与和弦模板做相关得到帧级标签，再压缩成 ``(标签, 起止时间)`` 的和弦段序列。
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from raga.chords.templates import chord_templates
from raga.chroma import chromagram, normalize_chroma
from raga.utils import FloatArray, frame_times


@dataclass(frozen=True)
class ChordSegment:
    """一段时间内保持不变的和弦标签。"""

    label: str
    start: float
    end: float

    @property
    def duration(self) -> float:
        return self.end - self.start


def label_frames(chroma: FloatArray, qualities: tuple[str, ...] | None = None) -> list[str]:
    """给每帧色度打上最相似的和弦标签。

    模板与色度都单位化，因此点积即余弦相似度；逐帧取最大者。近乎静音的帧（色度全零）
    统一记为 ``"N"``（no-chord）。
    """
    labels, templates = chord_templates(qualities)
    norm = normalize_chroma(chroma, norm="l2")
    scores = norm @ templates.T
    best = np.argmax(scores, axis=1)
    active = norm.sum(axis=1) > 0
    return [labels[best[i]] if active[i] else "N" for i in range(norm.shape[0])]


def _segments_from_labels(
    labels: list[str], hop_length: int, sample_rate: int
) -> list[ChordSegment]:
    """把逐帧标签压缩成连续的和弦段。"""
    times = frame_times(len(labels), hop_length, sample_rate)
    segments: list[ChordSegment] = []
    if not labels:
        return segments
    start_idx = 0
    for i in range(1, len(labels)):
        if labels[i] != labels[start_idx]:
            segments.append(ChordSegment(labels[start_idx], float(times[start_idx]), float(times[i])))
            start_idx = i
    last_end = float(times[-1] + hop_length / sample_rate)
    segments.append(ChordSegment(labels[start_idx], float(times[start_idx]), last_end))
    return segments


def recognize_chords(
    signal: FloatArray,
    sample_rate: int,
    n_fft: int = 4096,
    hop_length: int = 2048,
    qualities: tuple[str, ...] | None = None,
) -> list[ChordSegment]:
    """从音频识别和弦进行，返回和弦段列表。"""
    chroma = chromagram(signal, sample_rate, n_fft=n_fft, hop_length=hop_length)
    labels = label_frames(chroma, qualities)
    return _segments_from_labels(labels, hop_length, sample_rate)
