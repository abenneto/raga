"""集中管理短时分析的公共参数。

把散落在各函数里的 ``n_fft`` / ``hop_length`` / ``fmin`` / ``fmax`` 等收拢到一个不可变
的配置对象，既方便复用，也保证同一次分析里各环节使用完全一致的分帧设置。
"""

from __future__ import annotations

from dataclasses import dataclass

from raga.exceptions import InvalidParameterError


@dataclass(frozen=True)
class AnalysisConfig:
    """音频分析的公共配置。

    时长相关字段以样点为单位；``fmax=None`` 表示奈奎斯特频率。默认值面向乐音信号：
    比语音更长的 FFT 以换取更细的频率分辨率，便于区分相邻半音。
    """

    sample_rate: int = 22050
    n_fft: int = 2048
    hop_length: int = 512
    win_length: int | None = None
    window: str = "hann"
    fmin: float = 55.0  # A1，覆盖大多数乐器的最低基频
    fmax: float | None = None

    def __post_init__(self) -> None:
        if self.sample_rate <= 0:
            raise InvalidParameterError("sample_rate 必须为正")
        if self.n_fft <= 0 or self.hop_length <= 0:
            raise InvalidParameterError("n_fft 与 hop_length 必须为正")
        if self.win_length is not None and self.win_length > self.n_fft:
            raise InvalidParameterError("win_length 不能大于 n_fft")
        top = self.fmax if self.fmax is not None else self.sample_rate / 2.0
        if not 0.0 < self.fmin < top <= self.sample_rate / 2.0:
            raise InvalidParameterError("需要满足 0 < fmin < fmax <= sr/2")

    @property
    def effective_fmax(self) -> float:
        """把 ``None`` 解析成具体的奈奎斯特频率。"""
        return self.fmax if self.fmax is not None else self.sample_rate / 2.0

    @property
    def effective_win_length(self) -> int:
        """把 ``None`` 解析成 ``n_fft``。"""
        return self.win_length if self.win_length is not None else self.n_fft
