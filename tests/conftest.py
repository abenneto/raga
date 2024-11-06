"""测试共享的合成信号与工具。

这里的 fixture 都是确定性的（固定随机种子或纯解析信号），保证测试可复现，不依赖
任何外部音频资源。
"""

from __future__ import annotations

import numpy as np
import pytest

from raga.utils import FloatArray


@pytest.fixture
def sample_rate() -> int:
    return 22050


def _sine(freq: float, duration: float, sr: int, amp: float = 0.5) -> FloatArray:
    t = np.arange(int(duration * sr), dtype=np.float64) / sr
    return amp * np.sin(2.0 * np.pi * freq * t)


@pytest.fixture
def sine_wave(sample_rate: int):
    """返回一个生成纯正弦的工厂函数。"""

    def make(freq: float, duration: float = 1.0, amp: float = 0.5) -> FloatArray:
        return _sine(freq, duration, sample_rate, amp)

    return make


@pytest.fixture
def a4_tone(sample_rate: int, sine_wave) -> FloatArray:
    """1 秒的 A4（440 Hz）纯音。"""
    return sine_wave(440.0, 1.0)


@pytest.fixture
def click_train(sample_rate: int):
    """返回一个按给定 BPM 生成脉冲串的工厂函数，用于节拍相关测试。"""

    def make(bpm: float, duration: float = 4.0) -> FloatArray:
        sig = np.zeros(int(duration * sample_rate), dtype=np.float64)
        period = int(round(sample_rate * 60.0 / bpm))
        sig[:: max(period, 1)] = 1.0
        return sig

    return make
