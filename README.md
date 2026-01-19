# 中文合成语音数据集生成工具

本仓库包含文本到语音（TTS）模型和工具，专门用于生成合成训练数据集，特别适用于语音相关模型的训练（如 [openWakeWord](https://github.com/dscripka/openWakeWord)）。

本项目已从原始的英文 TTS 模型（Nvidia Waveglow 和 VITS）升级为使用 **Coqui TTS**，特别是支持中文的 **XTTS v2** 模型。

## 特性

- ✅ **中文语音合成**: 使用 Coqui TTS XTTS v2 模型，完美支持中文文本
- ✅ **多语言支持**: 支持中文、英文、日语、韩语等多种语言
- ✅ **高质量音频**: 生成 16kHz, 16-bit PCM 单声道音频
- ✅ **灵活的模型选择**: XTTS、Glow-TTS、FastSpeech2 等多种模型
- ✅ **GPU 加速**: 支持 CUDA GPU 加速，显著提升生成速度
- ✅ **批量生成**: 支持从文件批量读取文本进行生成
- ✅ **语速控制**: 可调节语音生成速度
- ✅ **暂停检测**: 支持在检测到暂停时截断音频

## 支持的模型

- **XTTS v2**: 多语言端到端模型，推荐用于中文语音合成
- **Glow-TTS (中文)**: 专门优化的中文模型
- **Glow-TTS**: 通用高质量模型
- **FastSpeech2**: 快速推理模型

## 安装

1. 克隆仓库：
```bash
git clone https://github.com/dscripka/synthetic_speech_dataset_generation
cd synthetic_speech_dataset_generation
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

> **注意**: 如果在支持 GPU 的环境中安装，请确保安装与您的 GPU 配置兼容的 PyTorch 版本。虽然可以仅在 CPU 上生成数据，但使用 GPU 会显著提升生成速度。

3. 下载 TTS 模型：
```bash
python download_coqui_models.py
```

4. 测试安装：
```bash
python generate_clips.py --model XTTS --text "这是一个测试语音" --N 1 --enable_gpu --output_dir generated_clips
```

## 使用方法

### 基本用法

生成单个短语：
```bash
python generate_clips.py --model XTTS --text "打开办公室的灯" --N 1 --enable_gpu --output_dir output/
```

### 批量生成

从文件读取文本进行批量生成：
```bash
python generate_clips.py --model XTTS --input_file texts.txt --N 1000 --enable_gpu --output_dir output/
```

其中 `texts.txt` 文件格式为每行一个文本：
```
你好世界
打开客厅的灯
关闭空调
播放音乐
```

### 高级功能

使用不同模型：
```bash
# 使用中文专用模型
python generate_clips.py --model glow-tts-zh --text "你好" --N 10 --enable_gpu --output_dir output/

# 使用快速模型
python generate_clips.py --model fastspeech2 --text "Hello world" --N 10 --enable_gpu --output_dir output/
```

调整语速：
```bash
python generate_clips.py --model XTTS --text "这段话说得慢一些" --speaking_speed 0.8 --N 5 --enable_gpu --output_dir output/
```

在暂停处截断：
```bash
python generate_clips.py --model XTTS --text "你好，世界。这里有一个暂停" --truncate_at_pause --N 5 --enable_gpu --output_dir output/
```

### 完整参数说明

运行以下命令查看所有可用参数：
```bash
python generate_clips.py --help
```

主要参数：
- `--model`: TTS 模型（XTTS, glow-tts, fastspeech2, glow-tts-zh）
- `--text`: 要生成的文本
- `--input_file`: 包含文本的文件路径
- `--N`: 生成的音频数量
- `--enable_gpu`: 启用 GPU 加速
- `--output_dir`: 输出目录
- `--language`: 语言代码（zh=中文，en=英文等）
- `--speaking_speed`: 语速（1.0=正常）
- `--truncate_at_pause`: 在暂停处截断音频

## 文本格式支持

### 变体语法
支持使用 `|` 分隔符创建文本变体：
```
打开|开启 客厅|起居室 的灯|照明
```
生成时会随机选择变体组合。

### 占位符支持
使用 `<any>` 作为随机词占位符（需要词汇表文件）。

## 性能建议

- **强烈推荐使用 GPU**: CPU 生成速度非常慢
- **XTTS 模型**: 中文效果最佳，推荐优先使用
- **批量生成**: 对于大量数据生成，使用 `--input_file` 更高效
- **内存管理**: 生成大量数据时注意监控内存使用

## 故障排除

### 常见问题

1. **模型下载失败**: 确保网络连接正常，或手动下载模型
2. **CUDA 错误**: 检查 GPU 驱动和 CUDA 版本兼容性
3. **内存不足**: 减少批量大小或使用 CPU 模式
4. **中文显示问题**: 确保终端支持 UTF-8 编码

### 性能优化

- 使用 SSD 存储输出文件
- 增加系统内存以支持更大批量
- 使用更高性能的 GPU

## 许可证

本仓库中的代码使用 Apache 2.0 许可证。包含的 TTS 模型（以及来源仓库的相关代码）有各自的许可证，强烈建议查看原始仓库以确定许可证是否适合特定用例。

- [Coqui TTS](https://github.com/coqui-ai/TTS)

## 更新日志

### v2.0 (中文支持版本)
- 使用 Coqui TTS 替换原有的 Nvidia WaveGlow 和 VITS
- 添加完整的中文语音合成支持
- 新增 XTTS v2 多语言模型
- 改进的文本预处理和错误处理
- 更好的用户界面和中文文档