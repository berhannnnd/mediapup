"""
Video Merger - 视频合并模块
使用 ffmpeg 合并视频、音频和字幕
"""

import os
import subprocess
import re
from pathlib import Path
from typing import Optional, List
from dataclasses import dataclass


@dataclass
class MergeResult:
    """合并结果"""
    success: bool
    output_path: Optional[str] = None
    error: Optional[str] = None


class VideoMerger:
    """视频合并器"""
    
    def __init__(self, output_dir: str = "./downloads"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def merge_video_audio(
        self, 
        video_path: str, 
        audio_path: str, 
        output_name: Optional[str] = None
    ) -> MergeResult:
        """
        合并视频和音频
        
        Args:
            video_path: 视频文件路径
            audio_path: 音频文件路径
            output_name: 输出文件名（不含扩展名）
        
        Returns:
            MergeResult: 合并结果
        """
        try:
            video_path = Path(video_path)
            audio_path = Path(audio_path)
            
            if not video_path.exists():
                raise FileNotFoundError(f"视频文件不存在: {video_path}")
            if not audio_path.exists():
                raise FileNotFoundError(f"音频文件不存在: {audio_path}")
            
            if output_name is None:
                output_name = video_path.stem.replace('.f', '_merged')
            
            output_path = self.output_dir / f"{output_name}.mp4"
            
            cmd = [
                "ffmpeg", "-y",
                "-i", str(video_path),
                "-i", str(audio_path),
                "-c:v", "copy",
                "-c:a", "aac",
                str(output_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                raise Exception(f"合并失败: {result.stderr}")
            
            return MergeResult(success=True, output_path=str(output_path))
            
        except Exception as e:
            return MergeResult(success=False, error=str(e))
    
    def embed_subtitle(
        self,
        video_path: str,
        subtitle_path: str,
        output_name: Optional[str] = None,
        hard_sub: bool = False
    ) -> MergeResult:
        """
        嵌入字幕到视频
        
        Args:
            video_path: 视频文件路径
            subtitle_path: 字幕文件路径
            output_name: 输出文件名
            hard_sub: True=硬字幕(烧录), False=软字幕(可切换)
        
        Returns:
            MergeResult: 合并结果
        """
        try:
            video_path = Path(video_path)
            subtitle_path = Path(subtitle_path)
            
            if not video_path.exists():
                raise FileNotFoundError(f"视频文件不存在: {video_path}")
            if not subtitle_path.exists():
                raise FileNotFoundError(f"字幕文件不存在: {subtitle_path}")
            
            if output_name is None:
                output_name = f"{video_path.stem}_subtitled"
            
            output_path = self.output_dir / f"{output_name}.mp4"
            
            if hard_sub:
                # 硬字幕 - 烧录到视频中
                cmd = [
                    "ffmpeg", "-y",
                    "-i", str(video_path),
                    "-vf", f"subtitles={str(subtitle_path)}",
                    "-c:a", "copy",
                    str(output_path)
                ]
            else:
                # 软字幕 - 可以切换开关
                cmd = [
                    "ffmpeg", "-y",
                    "-i", str(video_path),
                    "-i", str(subtitle_path),
                    "-c:v", "copy",
                    "-c:a", "copy",
                    "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=eng",
                    str(output_path)
                ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                raise Exception(f"字幕嵌入失败: {result.stderr}")
            
            return MergeResult(success=True, output_path=str(output_path))
            
        except Exception as e:
            return MergeResult(success=False, error=str(e))
    
    def embed_multiple_subtitles(
        self,
        video_path: str,
        subtitle_paths: List[str],
        output_name: Optional[str] = None
    ) -> MergeResult:
        """
        嵌入多个字幕轨道
        
        Args:
            video_path: 视频文件路径
            subtitle_paths: 字幕文件路径列表
            output_name: 输出文件名
        
        Returns:
            MergeResult: 合并结果
        """
        try:
            video_path = Path(video_path)
            if not video_path.exists():
                raise FileNotFoundError(f"视频文件不存在: {video_path}")
            
            if output_name is None:
                output_name = f"{video_path.stem}_multi_sub"
            
            output_path = self.output_dir / f"{output_name}.mp4"
            
            # 构建 ffmpeg 命令
            cmd = ["ffmpeg", "-y", "-i", str(video_path)]
            
            # 添加所有字幕输入
            for sub_path in subtitle_paths:
                if Path(sub_path).exists():
                    cmd.extend(["-i", sub_path])
            
            # 映射所有流
            cmd.extend(["-map", "0:v", "-map", "0:a?"])
            for i in range(len(subtitle_paths)):
                cmd.extend(["-map", f"{i+1}:s?"])
            
            # 编码设置
            cmd.extend([
                "-c:v", "copy",
                "-c:a", "copy", 
                "-c:s", "mov_text",
                str(output_path)
            ])
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                raise Exception(f"多字幕嵌入失败: {result.stderr}")
            
            return MergeResult(success=True, output_path=str(output_path))
            
        except Exception as e:
            return MergeResult(success=False, error=str(e))


def clean_vtt_subtitle(input_path: str, output_path: Optional[str] = None) -> str:
    """
    清理 VTT 字幕文件（去除重复）
    复用 clean_subtitles.py 的逻辑
    """
    import re
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 分割成块
    blocks = content.split('\n\n')
    entries = []
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) < 2:
            continue
        
        timestamp_line = None
        text_lines = []
        
        for line in lines:
            if '-->' in line:
                timestamp_line = line
            elif timestamp_line and line.strip():
                text_lines.append(line)
        
        if not timestamp_line or not text_lines:
            continue
        
        match = re.match(r'(\d{2}:\d{2}:\d{2}\.\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}\.\d{3})', timestamp_line)
        if not match:
            continue
        
        # 清理文本
        text = text_lines[0]
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\d{2}:\d{2}:\d{2}\.\d{3}', '', text)
        text = text.replace('&amp;', '&')
        text = ' '.join(text.split()).strip()
        
        if not text:
            continue
            
        entries.append({
            'start': match.group(1),
            'end': match.group(2),
            'text': text
        })
    
    # 去重
    deduplicated = []
    prev_text = None
    
    for entry in entries:
        if entry['text'] != prev_text:
            deduplicated.append(entry)
            prev_text = entry['text']
        elif deduplicated:
            deduplicated[-1]['end'] = entry['end']
    
    # 写入清理后的 SRT
    if output_path is None:
        output_path = input_path.replace('.vtt', '.clean.srt')
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for idx, entry in enumerate(deduplicated, 1):
            start = entry['start'].replace('.', ',')
            end = entry['end'].replace('.', ',')
            f.write(f"{idx}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{entry['text']}\n\n")
    
    return output_path


# 测试
if __name__ == "__main__":
    merger = VideoMerger()
    print("VideoMerger 模块加载成功")
