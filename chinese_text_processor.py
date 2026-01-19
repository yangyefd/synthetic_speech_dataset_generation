# -*- coding: utf-8 -*-
"""
中文文本预处理工具
用于生成适合 TTS 合成的中文文本
"""

import re
import random

class ChineseTextProcessor:
    """中文文本处理器"""
    
    def __init__(self):
        # 常见的语音指令关键词
        self.smart_home_commands = [
            "打开", "关闭", "开启", "关掉", "启动", "停止",
            "调亮", "调暗", "增加", "减少", "设置", "播放",
            "暂停", "继续", "上一首", "下一首", "音量",
            "温度", "湿度", "空调", "风扇", "电视", "音响"
        ]
        
        self.room_names = [
            "客厅", "卧室", "厨房", "卫生间", "书房", "阳台",
            "主卧", "次卧", "儿童房", "餐厅", "玄关", "走廊"
        ]
        
        self.device_names = [
            "灯", "台灯", "吊灯", "壁灯", "射灯", "LED灯",
            "空调", "风扇", "电视", "音响", "热水器", "洗衣机",
            "窗帘", "百叶窗", "投影仪", "加湿器", "净化器"
        ]
    
    def normalize_text(self, text):
        """标准化中文文本"""
        # 移除多余的空格和特殊字符
        text = re.sub(r'\s+', '', text)
        text = re.sub(r'[^\u4e00-\u9fff\w\s，。！？、；：""''（）【】]', '', text)
        
        # 确保标点符号前后没有空格
        text = re.sub(r'\s*([，。！？、；：])\s*', r'\1', text)
        
        return text.strip()
    
    def generate_smart_home_commands(self, count=100):
        """生成智能家居语音命令"""
        commands = []
        
        patterns = [
            "{action}{room}的{device}",
            "{action}{device}",
            "请{action}{room}的{device}",
            "帮我{action}{device}",
            "现在{action}{room}里的{device}",
        ]
        
        for _ in range(count):
            pattern = random.choice(patterns)
            command = pattern.format(
                action=random.choice(self.smart_home_commands),
                room=random.choice(self.room_names),
                device=random.choice(self.device_names)
            )
            commands.append(self.normalize_text(command))
        
        return list(set(commands))  # 去重
    
    def create_text_variations(self, base_text):
        """创建文本变体（用于 generate_clips.py 的 | 语法）"""
        # 同义词替换
        synonyms = {
            "打开": "开启|启动|打开",
            "关闭": "关掉|关闭|停止",
            "客厅": "客厅|起居室|大厅",
            "卧室": "卧室|睡房|房间",
            "灯": "灯|照明|灯光",
            "空调": "空调|冷气|制冷",
            "音响": "音响|音箱|扬声器"
        }
        
        result = base_text
        for word, variants in synonyms.items():
            if word in result:
                result = result.replace(word, variants)
        
        return result
    
    def generate_wake_words(self, count=50):
        """生成唤醒词"""
        wake_words = [
            "小爱同学", "天猫精灵", "小度小度", "Hey Siri",
            "小助手", "智能助手", "语音助手", "小管家",
            "嗨小智", "你好助手", "小秘书", "智能家居"
        ]
        
        return random.choices(wake_words, k=count)

def main():
    """主函数 - 生成示例文本文件"""
    processor = ChineseTextProcessor()
    
    # 生成智能家居命令
    commands = processor.generate_smart_home_commands(200)
    
    # 生成唤醒词
    wake_words = processor.generate_wake_words(50)
    
    # 添加一些手工精选的短语
    manual_phrases = [
        "你好",
        "谢谢",
        "再见",
        "帮助",
        "取消",
        "确认",
        "是的",
        "不是",
        "好的",
        "不要",
        "现在几点",
        "今天天气怎么样",
        "播放音乐",
        "停止播放",
        "音量大一点",
        "音量小一点",
        "下一首歌",
        "上一首歌",
        "重复播放",
        "随机播放"
    ]
    
    # 创建变体版本
    variant_commands = []
    for cmd in commands[:50]:  # 只为前50个命令创建变体
        variant = processor.create_text_variations(cmd)
        if '|' in variant:
            variant_commands.append(variant)
    
    # 保存到文件
    with open('data/chinese_smart_home_commands.txt', 'w', encoding='utf-8') as f:
        f.write("# 中文智能家居语音命令\n")
        f.write("# 每行一个命令\n\n")
        for cmd in commands:
            f.write(cmd + '\n')
    
    with open('data/chinese_wake_words.txt', 'w', encoding='utf-8') as f:
        f.write("# 中文唤醒词\n")
        f.write("# 每行一个唤醒词\n\n")
        for word in set(wake_words):  # 去重
            f.write(word + '\n')
    
    with open('data/chinese_manual_phrases.txt', 'w', encoding='utf-8') as f:
        f.write("# 中文常用短语\n")
        f.write("# 每行一个短语\n\n")
        for phrase in manual_phrases:
            f.write(phrase + '\n')
    
    with open('data/chinese_variant_commands.txt', 'w', encoding='utf-8') as f:
        f.write("# 中文变体命令（使用 | 分隔符）\n")
        f.write("# 每行一个变体命令，生成时会随机选择变体\n\n")
        for variant in variant_commands:
            f.write(variant + '\n')
    
    print(f"✓ 已生成以下文件:")
    print(f"  - data/chinese_smart_home_commands.txt ({len(commands)} 条命令)")
    print(f"  - data/chinese_wake_words.txt ({len(set(wake_words))} 个唤醒词)")
    print(f"  - data/chinese_manual_phrases.txt ({len(manual_phrases)} 个短语)")
    print(f"  - data/chinese_variant_commands.txt ({len(variant_commands)} 个变体命令)")
    print("\n示例用法:")
    print("  python generate_clips.py --model XTTS --input_file data/chinese_smart_home_commands.txt --N 1000 --enable_gpu --output_dir output/")

if __name__ == "__main__":
    main()