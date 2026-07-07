"""音阶与调式定义。

每种调式用一个升序的半音音程集合表示（相对主音，落在一个八度内）。这些集合既用于生成，
也用于把随机音高“吸附”回音阶内。
"""

from __future__ import annotations

from raga.exceptions import InvalidParameterError

# 常见调式的音程（相对主音的半音数）。
SCALES: dict[str, tuple[int, ...]] = {
    "major": (0, 2, 4, 5, 7, 9, 11),
    "natural_minor": (0, 2, 3, 5, 7, 8, 10),
    "harmonic_minor": (0, 2, 3, 5, 7, 8, 11),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "phrygian": (0, 1, 3, 5, 7, 8, 10),
    "lydian": (0, 2, 4, 6, 7, 9, 11),
    "mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "pentatonic_major": (0, 2, 4, 7, 9),
    "pentatonic_minor": (0, 3, 5, 7, 10),
}


def scale_intervals(name: str) -> tuple[int, ...]:
    """按名字取音阶音程；未知名字抛出 :class:`InvalidParameterError`。"""
    try:
        return SCALES[name]
    except KeyError:
        valid = ", ".join(sorted(SCALES))
        raise InvalidParameterError(f"未知的调式 {name!r}，可选：{valid}") from None
