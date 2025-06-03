# API 参考

以下按模块列出主要的公开接口。顶层 `raga.*` 重新导出了最常用的一批，其余可从子模块导入。

## 顶层 `raga`

| 名称 | 说明 |
| --- | --- |
| `read_wav(path, mono=True)` | 读取 WAV，返回 `(signal, sr)` |
| `write_wav(path, signal, sr)` | 写出 16-bit PCM 的 WAV |
| `stft(signal, n_fft=2048, ...)` | 短时傅里叶变换 |
| `spectrogram(signal, ..., power=2.0)` | 功率/幅度谱图 |
| `estimate_f0(signal, sr, method="yin")` | 逐帧基频（Hz） |
| `f0_to_midi(f0, quantize=False)` | F0 → MIDI 音高轨迹 |
| `chromagram(signal, sr, ...)` | 12 维色度图 |
| `detect_onsets(signal, sr, ...)` | 起始点时间与包络 |
| `estimate_tempo(signal, sr, ...)` | 速度（BPM） |
| `track_beats(signal, sr, ...)` | 节拍时间与速度 |
| `estimate_key(signal, sr)` | 调性 `KeyResult` |
| `recognize_chords(signal, sr, ...)` | 和弦段列表 |
| `extract_melody(signal, sr, ...)` | 旋律音符列表 |
| `random_walk_melody(...)` | 生成旋律 `Score` |
| `chord_progression(...)` | 生成和弦进行 `Score` |
| `write_midi(score, path)` / `read_score(path)` | 乐谱 ↔ MIDI |

## `raga.notes`

- `hz_to_midi(freq)` / `midi_to_hz(midi)`：频率与 MIDI 音高互换。
- `cents_between(f1, f2)`：音分差。
- `midi_to_note_name(midi, use_flats=False)` / `note_name_to_midi(name)`：音名与 MIDI 互换。
- `pitch_class_name(pc)`：音级号 → 音名。

## `raga.pitch`

- `f0_autocorrelation(...)` / `f0_yin(...)`：两种估计器。
- `estimate_f0(signal, sr, method=...)`：统一入口。
- `voiced_flags(f0)`：有基音布尔标记。

## `raga.chords`

- `recognize_chords(signal, sr, ..., smooth=5)` → `list[ChordSegment]`。
- `ChordSegment(label, start, end)`：`.duration` 给出时长。
- `chord_templates(qualities=None)` → `(labels, matrix)`。

## `raga.score` 与 `raga.midi`

- `Note(pitch, start, end, velocity=80)`、`Track`、`Score`。
- `score_to_midi(score, ticks_per_beat=480)` / `midi_to_score(midi)`。
- `raga.midi.writer.MidiFile` / `MidiTrack` / `NoteEvent`，`raga.midi.reader.read_midi`。

## `raga.generate`

- `random_walk_melody(tonic, scale, n_notes, tempo_bpm, seed, ...)`。
- `MarkovMelody().fit(pitches).generate(n_notes, seed, ...)`。
- `chord_progression(tonic, scale, n_chords, seed, ...)`。
- `build_scale(tonic, name, low, high)`、`snap_to_scale(pitch, tonic, name)`、`SCALES`。

所有接受 `seed` 的函数在相同种子下结果完全一致。
