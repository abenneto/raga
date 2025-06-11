"""示例：生成一小段五声音阶旋律并写成 MIDI。

展示两种生成方式：受调式约束的随机游走，以及从一小段示例旋律学到的马尔可夫模型。
运行：``python examples/generate_melody/make_tune.py``
"""

from __future__ import annotations

import raga
from raga.generate import MarkovMelody


def main() -> None:
    # 1) 随机游走：A 小调五声，固定种子保证可复现。
    walk = raga.random_walk_melody(
        tonic=raga.note_name_to_midi("A") % 12,
        scale="pentatonic_minor",
        n_notes=24,
        tempo_bpm=96.0,
        seed=42,
    )
    raga.write_midi(walk, "walk.mid")
    print("随机游走旋律 -> walk.mid")
    print("  ", " ".join(raga.midi_to_note_name(n.pitch) for n in walk.tracks[0].notes[:8]), "...")

    # 2) 马尔可夫：用一小段童谣旋律训练再采样。
    theme = [67, 67, 69, 67, 72, 71, 67, 67, 69, 67, 74, 72]
    model = MarkovMelody().fit(theme)
    tune = model.generate(n_notes=16, tempo_bpm=100.0, seed=7)
    raga.write_midi(tune, "markov.mid")
    print("马尔可夫旋律 -> markov.mid")


if __name__ == "__main__":
    main()
