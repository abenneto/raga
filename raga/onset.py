"""起始点（onset）检测。

用谱通量（spectral flux）刻画“能量突然增加”的时刻，再做自适应峰值挑选，得到起始点的帧
索引。它是节拍跟踪与音符切分的公共前端。
"""

from __future__ import annotations

import numpy as np

from raga.spectral import stft
from raga.utils import FloatArray, as_float_array


def spectral_flux(
    signal: FloatArray,
    n_fft: int = 2048,
    hop_length: int = 512,
    log_compression: float = 1.0,
) -> FloatArray:
    """计算谱通量包络。

    对幅度谱做 ``log(1 + gamma * |X|)`` 压缩后，累加相邻帧之间的正向差分（半波整流）。
    只保留能量上升部分，因此对“音符起奏”敏感、对衰减不敏感。返回长度为帧数的一维包络。
    """
    mag = np.abs(stft(as_float_array(signal), n_fft=n_fft, hop_length=hop_length))
    if log_compression > 0:
        mag = np.log1p(log_compression * mag)
    diff = np.diff(mag, axis=0, prepend=mag[:1])
    flux = np.maximum(diff, 0.0).sum(axis=1)
    peak = float(flux.max())
    if peak > 0:
        flux = flux / peak
    return flux
