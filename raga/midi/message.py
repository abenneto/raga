"""MIDI 底层字节编解码：变长量（VLQ）与基础事件。

SMF 用“变长量”存储时间增量与部分长度字段：每字节低 7 位有效，最高位为 1 表示后面还有
字节。这里把编码 / 解码与事件构造集中在一处，供 writer / reader 复用。
"""

from __future__ import annotations

from raga.exceptions import MidiError


def encode_varlen(value: int) -> bytes:
    """把非负整数编码成 MIDI 变长量。"""
    if value < 0:
        raise MidiError(f"变长量不能为负：{value}")
    buffer = [value & 0x7F]
    value >>= 7
    while value:
        buffer.append((value & 0x7F) | 0x80)
        value >>= 7
    return bytes(reversed(buffer))


def decode_varlen(data: bytes, offset: int = 0) -> tuple[int, int]:
    """从 ``data[offset:]`` 解码一个变长量，返回 ``(value, next_offset)``。"""
    value = 0
    pos = offset
    while True:
        if pos >= len(data):
            raise MidiError("变长量在数据结束前未终止")
        byte = data[pos]
        value = (value << 7) | (byte & 0x7F)
        pos += 1
        if not byte & 0x80:
            break
    return value, pos
