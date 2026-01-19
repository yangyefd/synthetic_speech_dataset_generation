# -*- coding: utf-8 -*-
"""
使用 Coqui TTS 生成中文合成语音数据集
支持 XTTS v2（多语言）、Glow-TTS（中文特定）等模型
"""

from pathlib import Path
import argparse
import re
import os
import random
import numpy as np
import warnings

warnings.filterwarnings('ignore')

parser = argparse.ArgumentParser(
    description="使用 Coqui TTS 生成 16kHz, 16-bit PCM, 单通道合成语音用于数据集生成",
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog="""
示例用法:
  # 使用 XTTS 模型生成中文语音
  python generate_clips.py --model XTTS --text "打开办公室的灯" --N 100 --enable_gpu --output_dir output/

  # 使用从文件读取文本
  python generate_clips.py --model XTTS --input_file texts.txt --N 1000 --enable_gpu --output_dir output/

  # 使用中文特定模型（需要下载中文模型）
  python generate_clips.py --model glow-tts-zh --text "你好世界" --N 50 --enable_gpu --output_dir output/
    """
)

requiredNamed = parser.add_argument_group('required named arguments')
requiredNamed.add_argument(
    "--model", 
    metavar='', 
    type=str, 
    choices=['XTTS', 'glow-tts', 'fastspeech2', 'glow-tts-zh'],
    help="使用的 TTS 模型: XTTS (推荐用于中文), glow-tts, fastspeech2, glow-tts-zh (中文特定)"
)
requiredNamed.add_argument(
    "--enable_gpu", 
    action='store_true', 
    help="是否使用 GPU（强烈推荐，CPU 速度会非常慢）"
)
requiredNamed.add_argument(
    "--text", 
    metavar='', 
    type=str, 
    default="",
    help="要生成的文本"
)
requiredNamed.add_argument(
    '--input_file', 
    metavar='', 
    type=str, 
    help="包含要生成文本的文件，每行一个文本。如提供此参数，--text 参数将被忽略",
    default=""
)
requiredNamed.add_argument(
    "--N", 
    metavar='', 
    type=int, 
    default=1,
    help="生成的短语总数（默认: 1）"
)
requiredNamed.add_argument(
    "--output_dir", 
    metavar='', 
    type=str, 
    help="生成的短语输出目录"
)
requiredNamed.add_argument(
    "--max_per_speaker", 
    metavar='', 
    type=int, 
    default=1,
    help="每个说话人的最大生成次数（默认: 1）"
)

optionalNamed = parser.add_argument_group('optional arguments')
optionalNamed.add_argument(
    "--truncate_at_pause", 
    action='store_true',
    help="在第一个暂停处截断音频（使用沉默检测启发式方法）"
)
optionalNamed.add_argument(
    "--pause_min_start", 
    metavar='', 
    type=int, 
    default=8000,
    help="搜索暂停的最小样本数 @16kHz（默认: 8000）"
)
optionalNamed.add_argument(
    "--pause_max_end", 
    metavar='', 
    type=int, 
    default=16000,
    help="搜索暂停的最大样本数 @16kHz（默认: 16000）"
)
optionalNamed.add_argument(
    "--speaking_speed", 
    metavar='', 
    type=float, 
    default=1.0,
    help="语速（1.0 = 正常速度，默认: 1.0）"
)
optionalNamed.add_argument(
    "--language",
    metavar='',
    type=str,
    default="zh",
    choices=['zh', 'en', 'ja', 'ko', 'es', 'fr', 'de', 'it', 'pt', 'ru'],
    help="语言代码（默认: zh 中文）"
)
optionalNamed.add_argument(
    "--speaker_idx",
    metavar='',
    type=int,
    default=0,
    help="XTTS 模型的说话人索引（0-6，默认: 0）"
)

# 辅助函数
def get_silence_times(dat, max_end, min_start=0, std_thresh=100, longest_first=True):
    """检测音频中的沉默段"""
    if dat.max() == 0:
        return []
    
    x = np.arange(min_start, len(dat), 100)
    y = np.array([np.std(dat[i:i+200]) for i in range(min_start, len(dat), 100)])
    silence_spans = ''.join([str(int(i)) for i in (y>0) & (y <= std_thresh)])
    silence_spans = [(x[i.span()[0]], x[i.span()[1]-1]) for i in list(re.finditer("1+", silence_spans))]
    silence_spans = [i for i in silence_spans if i[0] <= max_end]
    silence_spans = [i for i in silence_spans if i[1] - i[0] > 100]
    if longest_first:
        silence_spans = sorted(silence_spans, key=lambda x: x[1] - x[0], reverse=True)
    return silence_spans

def get_random_variation(txt):
    """生成文本的随机变体"""
    positions = txt.split()
    words = [i.split("|") for i in positions]
    variation = " ".join([random.choice(i) for i in words])
    return re.sub(r"\s+", " ", variation)

def preprocess_chinese_text(text):
    """预处理中文文本"""
    # 移除多余空格
    text = re.sub(r"\s+", " ", text).strip()
    # 确保中文文本没有多余空格（中文不需要空格分隔）
    text = re.sub(r"(\u4e00-\u9fff)\s+(\u4e00-\u9fff)", r"\1\2", text)
    return text

# 解析参数
args = parser.parse_args()

# 验证必需参数
if not args.model:
    parser.error("必须指定 --model 参数")
if not args.output_dir:
    parser.error("必须指定 --output_dir 参数")
if not args.text and not args.input_file:
    parser.error("必须指定 --text 或 --input_file 参数")

# 创建输出目录
out_dir = Path(args.output_dir)
if not out_dir.exists():
    os.makedirs(out_dir, exist_ok=True)

# 导入 TTS
try:
    from TTS.api import TTS
    import torch
    import torchaudio
    from scipy.io.wavfile import write
    from tqdm import tqdm
    import uuid
    import librosa
except ImportError as e:
    print(f"错误: 缺少必需的库 - {e}")
    print("请运行: pip install TTS torch torchaudio scipy librosa")
    exit(1)

# 选择使用 GPU 还是 CPU
gpu = args.enable_gpu and torch.cuda.is_available()
if args.enable_gpu and not torch.cuda.is_available():
    print("警告: 请求使用 GPU，但未检测到 CUDA。将使用 CPU（可能很慢）。")

# 加载 TTS 模型
print(f"\n正在加载 {args.model} 模型...")
print(f"GPU: {'启用' if gpu else '禁用'}")

try:
    if args.model == "XTTS":
        # XTTS v2: 推荐用于多语言包括中文
        tts = TTS(model_name="tts_models/multilingual/multi-dataset/xtts_v2", gpu=gpu, progress_bar=True)
        n_speakers = 2  # XTTS 有 6 个预定义说话人，但可以使用声音克隆
    elif args.model == "glow-tts-zh":
        # 中文特定优化模型
        tts = TTS(model_name="tts_models/zh-CN/baker/glow-tts", gpu=gpu, progress_bar=True)
        n_speakers = 1
    elif args.model == "glow-tts":
        # Glow-TTS 通用模型
        tts = TTS(model_name="tts_models/en/ljspeech/glow-tts", gpu=gpu, progress_bar=True)
        n_speakers = 1
    elif args.model == "fastspeech2":
        # FastSpeech2: 快速推理
        tts = TTS(model_name="tts_models/en/ljspeech/fastspeech2", gpu=gpu, progress_bar=True)
        n_speakers = 1
    else:
        raise ValueError(f"未知的模型: {args.model}")
    
    print(f"✓ 模型加载成功")
except Exception as e:
    print(f"✗ 模型加载失败: {e}")
    print("请确保已运行 python download_coqui_models.py 下载模型")
    exit(1)

# 读取生成文本
if args.input_file == "":
    texts = [args.text] * args.N
else:
    with open(args.input_file, 'r', encoding='utf-8') as f:
        texts = [line.strip() for line in f.readlines() if line.strip()]
    # 如果提供的文本少于 N，则重复
    while len(texts) < args.N:
        texts.extend(texts)
    texts = texts[:args.N]

# 处理文本变体
processed_texts = []
for text in texts:
    # 应用文本变体
    if "<any>" in text:
        # 注意: 这里假设您有英文单词列表，对中文可以跳过
        text = text
    if "|" in text:
        text = get_random_variation(text)
    # 预处理中文文本
    text = preprocess_chinese_text(text)
    processed_texts.append(text)

# 生成音频
print(f"\n开始生成 {len(texts)} 个音频剪辑...")
sr = 16000
cnt = 0

try:
    for idx, text in tqdm(enumerate(processed_texts), total=len(processed_texts), desc="生成中"):
        try:
            # 生成语音
            if args.model == "XTTS":
                # XTTS 支持说话人索引或声音克隆
                speaker_idx = idx % 6 if args.speaker_idx is None else args.speaker_idx
                # 生成音频
                wav = tts.tts(text=text, speaker_idx=speaker_idx, language_idx=args.language, gpu=gpu)
                audio = np.array(wav)
                # 如果需要，调整采样率
                if len(audio.shape) > 1:
                    audio = audio[0]  # 取第一个通道
            else:
                # 其他模型
                wav = tts.tts(text=text, gpu=gpu)
                audio = np.array(wav)
                if len(audio.shape) > 1:
                    audio = audio[0]
            
            # 调整速度
            if args.speaking_speed != 1.0:
                audio = librosa.effects.time_stretch(audio, rate=args.speaking_speed)
            
            # 截断在暂停处
            if args.truncate_at_pause and audio is not None:
                breaks = get_silence_times(
                    (audio * 32767).astype(np.int16),
                    min_start=args.pause_min_start,
                    max_end=args.pause_max_end
                )
                if breaks:
                    audio = audio[0:breaks[0][0]/sr]
            
            # 转换为 16-bit PCM
            audio_int16 = (audio * 32767).astype(np.int16)
            
            # 保存
            if audio_int16 is not None and len(audio_int16) > 0:
                write(os.path.join(args.output_dir, f"{uuid.uuid4().hex}.wav"), sr, audio_int16)
                cnt += 1
        
        except Exception as e:
            print(f"\n⚠ 文本 '{text[:20]}...' 生成失败: {e}")
            continue

except KeyboardInterrupt:
    print("\n\n用户中断生成过程")

print(f"\n✓ 成功生成 {cnt} 个音频剪辑！")
print(f"✓ 输出目录: {args.output_dir}")