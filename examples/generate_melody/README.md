# 旋律生成示例

用两种方式生成旋律并写成 MIDI：

1. **随机游走**：在 A 小调五声音阶上做受约束的随机游走。
2. **马尔可夫模型**：从一小段示例旋律学转移概率再采样。

```bash
python examples/generate_melody/make_tune.py
```

会在当前目录写出 `walk.mid` 与 `markov.mid`。相同的 `seed` 每次产出完全相同的旋律。
