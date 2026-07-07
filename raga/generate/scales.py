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


def build_scale(tonic: int, name: str, low: int = 48, high: int = 84) -> list[int]:
    """在 ``[low, high]`` 音域内列出某调式的全部 MIDI 音高（升序）。

    ``tonic`` 为主音音级（0..11）。例如 ``build_scale(0, "major")`` 给出该音域里的所有 C
    大调白键。音域默认约为 C3..C6，覆盖常见旋律范围。
    """
    intervals = scale_intervals(name)
    if low > high:
        raise InvalidParameterError("音域下界不能高于上界")
    pitches = [pitch for pitch in range(low, high + 1) if (pitch - tonic) % 12 in intervals]
    if not pitches:
        raise InvalidParameterError("给定音域内没有任何音阶音")
    return pitches


def snap_to_scale(pitch: int, tonic: int, name: str) -> int:
    """把任意 MIDI 音高吸附到最近的音阶内音（平局时取较低者）。"""
    intervals = scale_intervals(name)
    best = pitch
    best_dist = 128
    for delta in range(-6, 7):
        candidate = pitch + delta
        if (candidate - tonic) % 12 in intervals and abs(delta) < best_dist:
            best_dist = abs(delta)
            best = candidate
    return best
