# 基频跟踪示例

对一段自合成的上滑正弦（A3 → A4）做 F0 估计，并把结果量化成音符打印出来。

```bash
python examples/pitch_track/track_pitch.py
```

无需任何外部音频文件。要换成真实音频，把 `make_glide(...)` 换成
`raga.read_wav("your.wav")` 即可。
