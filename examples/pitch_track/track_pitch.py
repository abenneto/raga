"""示例：对一段合成的滑音做基频跟踪。

不依赖任何外部音频：脚本自己合成一段频率线性上滑的正弦，然后用 raga 估计 F0 并打印。
运行：``python examples/pitch_track/track_pitch.py``
"""

from __future__ import annotations

import numpy as np

import raga


def make_glide(sr: int = 22050, duration: float = 1.5) -> np.ndarray:
    """合成一段从 A3 滑到 A4 的正弦。"""
    t = np.arange(int(duration * sr), dtype=np.float64) / sr
    f_start, f_end = 220.0, 440.0
    freqs = np.linspace(f_start, f_end, t.size)
    phase = 2.0 * np.pi * np.cumsum(freqs) / sr
    return 0.5 * np.sin(phase)


def main() -> None:
    sr = 22050
    signal = make_glide(sr)

    f0 = raga.estimate_f0(signal, sr, method="yin")
    voiced = f0[f0 > 0]
    print(f"帧数 {f0.size}，有基音 {voiced.size} 帧")
    print(f"F0 范围约 {voiced.min():.1f} – {voiced.max():.1f} Hz")

    # 把整段量化成音符看看走向。
    for note in raga.extract_melody(signal, sr, min_duration=0.08):
        print(f"  {note.start:5.2f}s  {raga.midi_to_note_name(note.pitch)}")


if __name__ == "__main__":
    main()
