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


def smooth_labels(labels: list[str], window: int = 5) -> list[str]:
    """对帧级标签做滑动“众数”平滑，抑制相邻帧之间的抖动。

    真实和弦通常持续多帧，孤立的单帧跳变多半是色度噪声。这里在长度为 ``window`` 的滑窗
    里取出现次数最多的标签作为中心帧的输出；``window <= 1`` 时原样返回。
    """
    if window <= 1 or len(labels) <= window:
        return list(labels)
    half = window // 2
    out: list[str] = []
    for i in range(len(labels)):
        lo = max(0, i - half)
        hi = min(len(labels), i + half + 1)
        window_labels = labels[lo:hi]
        out.append(max(set(window_labels), key=window_labels.count))
    return out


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
            segments.append(
                ChordSegment(labels[start_idx], float(times[start_idx]), float(times[i]))
            )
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
    smooth: int = 5,
) -> list[ChordSegment]:
    """从音频识别和弦进行，返回和弦段列表。

    ``smooth`` 为帧级标签的中值平滑窗口（帧数），设为 0 或 1 关闭平滑。
    """
    chroma = chromagram(signal, sample_rate, n_fft=n_fft, hop_length=hop_length)
    labels = label_frames(chroma, qualities)
    labels = smooth_labels(labels, window=smooth)
    return _segments_from_labels(labels, hop_length, sample_rate)
