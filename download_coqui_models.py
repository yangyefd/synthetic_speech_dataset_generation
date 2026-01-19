#!/usr/bin/env python3
"""
下载 Coqui TTS 模型的脚本
支持中文的 XTTS v2 模型会在第一次使用时自动下载到 ~/.local/share/tts/tts_models/ 目录
"""

from pathlib import Path
import os

try:
    from TTS.api import TTS
    print("开始下载 Coqui TTS 模型...")
    
    # 创建模型目录
    models_dir = Path(os.path.expanduser("~")) / ".local" / "share" / "tts" / "tts_models"
    models_dir.mkdir(parents=True, exist_ok=True)
    
    # 下载 XTTS v2 模型（支持中文）
    print("\n1. 正在下载 XTTS v2 模型（支持多语言包括中文）...")
    print("   这可能需要几分钟，请耐心等待...")
    try:
        tts_xtts = TTS(model_name="tts_models/multilingual/multi-dataset/xtts_v2", gpu=True, progress_bar=True)
        print("   ✓ XTTS v2 模型下载成功")
    except Exception as e:
        print(f"   ⚠ GPU 下载失败，尝试 CPU 模式: {e}")
        tts_xtts = TTS(model_name="tts_models/multilingual/multi-dataset/xtts_v2", gpu=False, progress_bar=True)
        print("   ✓ XTTS v2 模型下载成功（CPU 模式）")
    
    # 可选：下载其他高质量模型作为替代
    print("\n2. 正在下载 Glow-TTS + HiFi-GAN 模型组合...")
    try:
        tts_glow = TTS(model_name="tts_models/zh-CN/baker/glow-tts", gpu=True, progress_bar=True)
        print("   ✓ 中文 Glow-TTS 模型下载成功")
    except Exception as e:
        print(f"   ⚠ 中文 Glow-TTS 模型下载失败（可选）: {e}")
        try:
            tts_glow = TTS(model_name="tts_models/en/ljspeech/glow-tts", gpu=True, progress_bar=True)
            print("   ✓ 英文 Glow-TTS 模型下载成功")
        except:
            print("   ⚠ Glow-TTS 模型下载失败（可选）")
    
    # 可选：下载 FastSpeech2 模型
    print("\n3. 正在下载 FastSpeech2 模型（快速推理）...")
    try:
        tts_fast = TTS(model_name="tts_models/en/ljspeech/fastspeech2", gpu=True, progress_bar=True)
        print("   ✓ FastSpeech2 模型下载成功")
    except Exception as e:
        print(f"   ⚠ FastSpeech2 模型下载失败（可选）: {e}")
    
    print("\n✓ 模型下载完成！")
    print(f"✓ 模型已保存到: {models_dir}")
    print("\n可用的模型:")
    print("  - XTTS v2: 多语言端到端模型，支持中文，推荐用于通用场景")
    print("  - Glow-TTS: 中文特定优化模型")
    print("  - FastSpeech2: 快速推理模型")
    
except ImportError:
    print("错误: TTS 库未安装")
    print("请运行: pip install TTS")
except Exception as e:
    print(f"错误: 模型下载失败 - {e}")
    print("\n您可以手动指定模型位置，或在首次运行 generate_clips.py 时自动下载")
