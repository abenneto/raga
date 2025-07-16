# 更新日志

本文件记录值得注意的变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

## [0.1.0] - 2026-07-08

### Added
- 音高估计（自相关 / YIN）、F0→音符量化与单声部旋律切分。
- 色度图、Krumhansl 调性估计、模板匹配和弦识别与中值平滑。
- 谱通量起始点、自相关测速、动态规划节拍跟踪。
- 零依赖的标准 MIDI 文件读写与 `Score` 乐谱容器。
- 符号生成：随机游走旋律、马尔可夫模型、功能和声进行。
- `raga` 命令行：`pitch` / `chords` / `key` / `tempo` / `gen` 子命令。

### Changed
- 自相关基频改为在局部极大里挑峰，避免纯音的高八度误判。
- 色度折叠改为矩阵乘，去掉逐音级的 Python 循环。

## [0.0.1]

### Added
- 项目骨架：包结构、打包配置、CI、lint/format/类型检查与测试脚手架。
- WAV 读写、分帧加窗、STFT 与谱图等基础短时分析原语。
- 音名 / 音级与频率换算工具。

[Unreleased]: https://github.com/abenneto/raga/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/abenneto/raga/compare/v0.0.1...v0.1.0
[0.0.1]: https://github.com/abenneto/raga/releases/tag/v0.0.1
