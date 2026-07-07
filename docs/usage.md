# 使用指南

## 安装

```bash
pip install -e .          # 从源码安装
pip install -e ".[dev]"   # 连同开发/测试依赖
```

要求 Python ≥ 3.9，运行时只依赖 NumPy 与 SciPy。

## 读入音频

```python
import raga

signal, sr = raga.read_wav("solo.wav")   # 归一化到 [-1, 1) 的单声道 float64
```

只支持 WAV。整数 PCM 会自动归一化，多声道默认混成单声道。

## 音高与旋律

```python
f0 = raga.estimate_f0(signal, sr, method="yin")   # 逐帧基频，Hz；无基音为 0
midi = raga.f0_to_midi(f0, quantize=True)          # 量化到半音，无基音为 NaN

notes = raga.extract_melody(signal, sr)            # 合并成音符事件
for n in notes[:5]:
    print(n.pitch, round(n.start, 2), round(n.duration, 2))
```

`estimate_f0` 提供 `"yin"` 与 `"autocorrelation"` 两种方法，前者更抗倍频错误。

## 节拍与速度

```python
tempo = raga.estimate_tempo(signal, sr)            # BPM
beats, tempo = raga.track_beats(signal, sr)        # 节拍时间（秒）+ BPM
onset_times, envelope = raga.detect_onsets(signal, sr)
```

## 调性与和弦

```python
key = raga.estimate_key(signal, sr)
print(key.name)                                    # 例如 "C major"

for seg in raga.recognize_chords(signal, sr):
    if seg.label != "N":
        print(f"{seg.start:.2f}-{seg.end:.2f}  {seg.label}")
```

## 生成与 MIDI

```python
# 受调式约束的随机游走旋律（给定种子即可复现）
score = raga.random_walk_melody(tonic=0, scale="major", n_notes=16, seed=0)
raga.write_midi(score, "tune.mid")

# 从示例旋律学一个马尔可夫模型再采样
from raga.generate import MarkovMelody
model = MarkovMelody().fit([60, 62, 64, 65, 67, 65, 64, 62])
tune = model.generate(n_notes=32, seed=1)

# 功能和声进行
from raga.generate import chord_progression
chords = chord_progression(tonic=0, scale="major", n_chords=4, seed=2)
```

读回同样简单：

```python
back = raga.read_score("tune.mid")
```

## 命令行

安装后提供 `raga` 命令：

```bash
raga pitch solo.wav -o f0.csv --method yin
raga chords solo.wav
raga key solo.wav
raga tempo solo.wav --show-beats
raga gen -o tune.mid --tonic A --scale pentatonic_minor --notes 24 --seed 7
```
