"""一阶马尔可夫旋律模型。

从示例旋律（MIDI 音高序列）统计相邻音高的转移频次，得到转移概率矩阵，再从中采样出风格
相近的新旋律。是最朴素、也最容易解释的符号生成基线。
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from raga.exceptions import InvalidParameterError
from raga.score import Score, Track


class MarkovMelody:
    """在一组音高上训练的一阶马尔可夫模型。"""

    def __init__(self) -> None:
        self._states: list[int] = []
        self._index: dict[int, int] = {}
        self._matrix: np.ndarray | None = None

    def fit(self, pitches: Sequence[int]) -> MarkovMelody:
        """从一段音高序列统计转移矩阵。序列至少要有两个音。"""
        seq = [int(p) for p in pitches]
        if len(seq) < 2:
            raise InvalidParameterError("训练序列至少需要两个音符")
        self._states = sorted(set(seq))
        self._index = {p: i for i, p in enumerate(self._states)}
        n = len(self._states)
        counts = np.zeros((n, n), dtype=np.float64)
        for a, b in zip(seq[:-1], seq[1:]):
            counts[self._index[a], self._index[b]] += 1.0
        # 行归一化；从未出现过后继的状态退回均匀分布，避免死胡同。
        row_sums = counts.sum(axis=1, keepdims=True)
        counts = np.where(row_sums > 0, counts / np.maximum(row_sums, 1.0), 1.0 / n)
        self._matrix = counts
        return self

    @property
    def states(self) -> list[int]:
        return list(self._states)

    def generate(
        self,
        n_notes: int = 16,
        tempo_bpm: float = 100.0,
        note_duration: float = 0.5,
        seed: int | None = None,
        start: int | None = None,
    ) -> Score:
        """采样出一条新旋律，返回单声部 :class:`~raga.score.Score`。"""
        if self._matrix is None:
            raise InvalidParameterError("请先调用 fit 训练模型")
        if n_notes <= 0:
            raise InvalidParameterError("n_notes 必须为正")

        rng = np.random.default_rng(seed)
        if start is not None:
            current = self._index.get(start, 0)
        else:
            current = int(rng.integers(len(self._states)))
        step = note_duration * 60.0 / tempo_bpm

        track = Track(name="markov")
        time = 0.0
        for _ in range(n_notes):
            pitch = self._states[current]
            track.add(pitch, time, time + step)
            time += step
            current = int(rng.choice(len(self._states), p=self._matrix[current]))
        return Score(tempo_bpm=tempo_bpm, tracks=[track])
