"""简单的符号音乐生成。

提供两类互补的旋律生成器——受调式约束的随机游走，以及从示例旋律学到的马尔可夫模型——
外加一个基于功能和声的自动和弦进行。全部走 :class:`numpy.random.Generator`，只要给定随机
种子就完全可复现，符合本库“离线、可复现”的定位。
"""

from __future__ import annotations

from raga.generate.harmony import chord_progression
from raga.generate.markov import MarkovMelody
from raga.generate.melody import random_walk_melody
from raga.generate.scales import SCALES, build_scale, scale_intervals, snap_to_scale

__all__ = [
    "SCALES",
    "MarkovMelody",
    "build_scale",
    "chord_progression",
    "random_walk_melody",
    "scale_intervals",
    "snap_to_scale",
]
