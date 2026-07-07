"""raga 使用的异常层次。

对外抛出的异常都继承自 :class:`RagaError`，因此调用方可以用一个
``except raga.RagaError`` 兜住本库产生的全部错误。
"""

from __future__ import annotations


class RagaError(Exception):
    """本库所有异常的基类。"""


class InvalidParameterError(RagaError, ValueError):
    """参数取值非法（例如负的帧长、越界的频率范围、未知的调式名）。"""


class AudioIOError(RagaError, OSError):
    """读写音频文件时发生的错误。"""


class MidiError(RagaError, ValueError):
    """MIDI 文件解析或编码时发生的错误。"""
