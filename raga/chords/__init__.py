"""和弦识别子包。

基于模板匹配：把逐帧色度向量与一组归一化和弦模板做相关，取最相似者作为帧级和弦标签，
再做中值平滑抑制抖动。纯离线、无需训练，适合作为教学与基线实现。
"""

from __future__ import annotations

from raga.chords.recognize import ChordSegment, recognize_chords
from raga.chords.templates import chord_templates

__all__ = ["ChordSegment", "chord_templates", "recognize_chords"]
