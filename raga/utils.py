"""通用的数组与数值辅助函数。

这里只放与具体音乐算法无关的小工具，让其它模块专注于自己的逻辑。
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from raga.exceptions import InvalidParameterError

#: 库内部统一使用的浮点数组类型别名。
FloatArray = NDArray[np.float64]

#: 避免 log(0) / 除零时使用的极小值。
EPS: float = float(np.finfo(np.float64).eps)


def as_float_array(x: ArrayLike) -> FloatArray:
    """把输入转换成连续的一维 ``float64`` 数组。

    二维（多声道）输入会触发异常——本库只处理单声道信号，是否混音由调用方决定。
    """
    arr = np.asarray(x, dtype=np.float64)
    if arr.ndim != 1:
        raise InvalidParameterError(f"期望一维信号，得到的是 {arr.ndim} 维数组")
    return np.ascontiguousarray(arr)


def check_positive(name: str, value: int | float) -> None:
    """校验 ``value`` 为正数，否则抛出 :class:`InvalidParameterError`。"""
    if value <= 0:
        raise InvalidParameterError(f"{name} 必须为正数，得到 {value!r}")


def next_power_of_two(n: int) -> int:
    """返回不小于 ``n`` 的最小 2 的幂。"""
    check_positive("n", n)
    return 1 if n == 1 else int(2 ** np.ceil(np.log2(n)))


def frame_times(n_frames: int, hop_length: int, sample_rate: int) -> FloatArray:
    """返回每一帧中心（这里取帧起点）对应的时间（秒）。

    帧级特征常常需要一条与之对齐的时间轴，集中在这里生成以保证各模块一致。
    """
    check_positive("hop_length", hop_length)
    check_positive("sample_rate", sample_rate)
    return np.arange(n_frames, dtype=np.float64) * hop_length / sample_rate


def normalize_columns(matrix: FloatArray, ord: float = 2.0) -> FloatArray:
    """按列归一化（默认 L2）。全零列保持为零，不会产生 NaN。"""
    norms = np.linalg.norm(matrix, ord=ord, axis=0, keepdims=True)
    return matrix / np.maximum(norms, EPS)
