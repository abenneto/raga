"""示例：合成一段 I–V–vi–IV 和弦进行并识别回来。

脚本自己把和弦渲染成叠加正弦，再用 raga 的模板匹配识别，检验识别结果是否与输入一致。
运行：``python examples/chord_recognition/recognize.py``
"""

from __future__ import annotations

import numpy as np

import raga
from raga.generate import chord_progression
from raga.score import score_to_midi


def render_score(score, sr: int = 22050) -> np.ndarray:
    """把一个 Score 渲染成叠加正弦的单声道音频。"""
    total = int(np.ceil(score.duration * sr)) + 1
    out = np.zeros(total, dtype=np.float64)
    for track in score.tracks:
        for note in track.notes:
            start = int(note.start * sr)
            end = int(note.end * sr)
            t = np.arange(end - start, dtype=np.float64) / sr
            freq = float(raga.midi_to_hz(note.pitch))
            out[start:end] += 0.2 * np.sin(2.0 * np.pi * freq * t)
    peak = np.max(np.abs(out))
    return out / peak if peak > 0 else out


def main() -> None:
    sr = 22050
    # 用生成器造一段确定的和弦进行，渲染成音频，再识别。
    progression = chord_progression(tonic=0, scale="major", n_chords=4, beats_per_chord=2.0, seed=0)
    _ = score_to_midi(progression)  # 也可 .save() 存成 MIDI
    audio = render_score(progression, sr)

    print("识别到的和弦段：")
    for seg in raga.recognize_chords(audio, sr):
        if seg.label != "N":
            print(f"  {seg.start:5.2f}s – {seg.end:5.2f}s  {seg.label}")

    print(f"整体调性：{raga.estimate_key(audio, sr).name}")


if __name__ == "__main__":
    main()
