#!/usr/bin/env python3
"""
清理 YouTube 自动生成的 VTT 字幕文件
去除重复的过渡片段，只保留完整的句子
"""

import re
from pathlib import Path

def clean_text(text):
    """清理文本，去除HTML标签和时间戳标记"""
    # 去除 <c> 标签和时间戳
    text = re.sub(r'<[^>]+>', '', text)
    # 去除内联时间戳
    text = re.sub(r'\d{2}:\d{2}:\d{2}\.\d{3}', '', text)
    # 清理 &amp; 等HTML实体
    text = text.replace('&amp;', '&')
    # 清理多余空格
    text = ' '.join(text.split())
    return text.strip()

def clean_vtt(input_path, output_path):
    """清理VTT文件 - 只保留完整句子，去除渐进式重复"""
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 分割成块
    blocks = content.split('\n\n')
    
    # 提取字幕条目
    entries = []
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) < 2:
            continue
        
        # 查找时间戳行
        timestamp_line = None
        text_lines = []
        
        for line in lines:
            if '-->' in line:
                timestamp_line = line
            elif timestamp_line and line.strip():
                text_lines.append(line)
        
        if not timestamp_line or not text_lines:
            continue
        
        # 解析时间戳
        match = re.match(r'(\d{2}:\d{2}:\d{2}\.\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}\.\d{3})', timestamp_line)
        if not match:
            continue
        
        start_time = match.group(1)
        end_time = match.group(2)
        
        # YouTube VTT 格式：
        # 第一行通常是上一句（完整）
        # 第二行是当前句（带时间戳的渐进）
        # 只取第一行的完整句子
        text = clean_text(text_lines[0])
        
        if not text:
            continue
            
        entries.append({
            'start': start_time,
            'end': end_time,
            'text': text
        })
    
    # 去除连续重复的文本，保留时间范围
    deduplicated = []
    prev_text = None
    
    for entry in entries:
        if entry['text'] != prev_text:
            deduplicated.append(entry)
            prev_text = entry['text']
        else:
            # 更新上一条的结束时间
            if deduplicated:
                deduplicated[-1]['end'] = entry['end']
    
    # 写入清理后的VTT
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('WEBVTT\n\n')
        
        for idx, entry in enumerate(deduplicated, 1):
            f.write(f"{idx}\n")
            f.write(f"{entry['start']} --> {entry['end']}\n")
            f.write(f"{entry['text']}\n\n")
    
    print(f"✅ 清理完成: {output_path}")
    print(f"   原始条目: {len(entries)}, 去重后: {len(deduplicated)}")
    return output_path

if __name__ == '__main__':
    # 处理两个英文视频的字幕
    base_dir = Path(__file__).parent / 'downloads'
    
    files = [
        ('I-X Seminar - Language Agents with Shunyu Yao.en.vtt', 
         'I-X Seminar - Language Agents with Shunyu Yao.clean.vtt'),
        ('Language Agents - Shunyu Yao PhD Defense.en.vtt',
         'Language Agents - Shunyu Yao PhD Defense.clean.vtt'),
    ]
    
    for input_name, output_name in files:
        input_path = base_dir / input_name
        output_path = base_dir / output_name
        if input_path.exists():
            clean_vtt(input_path, output_path)
        else:
            print(f"❌ 文件不存在: {input_path}")
