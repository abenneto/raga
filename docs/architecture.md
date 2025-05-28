# 架构说明

raga 是一个纯 NumPy/SciPy 的音乐信息检索（MIR）与符号生成工具箱。整体按“信号 → 帧级
特征 → 音乐结构 → 符号”自底向上分层，每一层只依赖下一层，不出现反向依赖。

## 分层

```
                ┌─────────────────────────────────────────┐
   符号层        │  score（Note/Track/Score） · midi（SMF 读写） · generate │
                └─────────────────────────────────────────┘
                ┌─────────────────────────────────────────┐
   结构层        │  pitch · chroma · onset · tempo · key · chords · melody   │
                └─────────────────────────────────────────┘
                ┌─────────────────────────────────────────┐
   基础层        │  io · framing · spectral · notes · utils · config         │
                └─────────────────────────────────────────┘
```

- **基础层**：音频读写（`io`）、分帧加窗（`framing`）、STFT 与谱图（`spectral`）、音高与
  频率换算（`notes`）、数组工具（`utils`）、公共参数（`config`）。
- **结构层**：从帧级特征估计音乐属性——基频（`pitch`）、色度（`chroma`）、起始点
  （`onset`）、速度与节拍（`tempo`）、调性（`key`）、和弦（`chords`）、旋律音符
  （`melody`）。
- **符号层**：`score` 提供以“秒 + MIDI 音高”描述的乐谱容器；`midi` 是零依赖的标准 MIDI
  文件读写；`generate` 提供受调式约束的旋律与功能和声进行。

## 设计约束

1. **只依赖 NumPy / SciPy。** 不引入音频库或深度学习框架，保证离线、可复现、易读。
2. **单声道 float64。** 所有信号在入口处归一化为 `[-1, 1)` 的一维 `float64`，避免各处重复
   处理声道与量化。
3. **帧级对齐。** 各特征共用 `framing` / `spectral` 的分帧约定，时间轴由 `utils.frame_times`
   统一生成，方便把不同特征叠在一起看。
4. **异常收敛。** 对外错误都继承自 `RagaError`，参数问题用 `InvalidParameterError`。

## 数据流示例

以“识别一段独奏的和弦并跟着生成一条旋律”为例：

```
read_wav → stft → chromagram ─┬─ key.estimate_key
                              └─ chords.recognize_chords
                     generate.random_walk_melody → score → midi.save
```
