"""
Video Downloader - 下载器模块
封装 yt-dlp 操作，支持进度回调
"""

import os
import re
import json
import subprocess
from pathlib import Path
from typing import Callable, Optional, Dict, Any, Tuple
from dataclasses import dataclass, field

# 尝试导入配置
try:
    from config import BILIBILI_BROWSER, COOKIES_FILE
except ImportError:
    BILIBILI_BROWSER = "chrome"
    COOKIES_FILE = ""


@dataclass
class DownloadProgress:
    """下载进度信息"""
    status: str = "pending"  # pending, downloading, processing, done, error
    progress: float = 0.0
    speed: str = ""
    eta: str = ""
    filename: str = ""
    message: str = ""


@dataclass
class DownloadResult:
    """下载结果"""
    success: bool
    video_path: Optional[str] = None
    audio_path: Optional[str] = None
    subtitle_paths: list = field(default_factory=list)
    merged_path: Optional[str] = None
    error: Optional[str] = None
    title: str = ""


class VideoDownloader:
    """视频下载器"""
    
    def __init__(self, output_dir: str = "./downloads"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def download(
        self, 
        url: str, 
        progress_callback: Optional[Callable[[DownloadProgress], None]] = None,
        max_height: int = 1080,
        download_subs: bool = True
    ) -> DownloadResult:
        """
        下载视频
        
        Args:
            url: 视频URL (YouTube/Bilibili等)
            progress_callback: 进度回调函数
            max_height: 最大视频高度
            download_subs: 是否下载字幕
        
        Returns:
            DownloadResult: 下载结果
        """
        progress = DownloadProgress(status="downloading", message="正在获取视频信息...")
        if progress_callback:
            progress_callback(progress)
        
        try:
            # 首先获取视频信息
            info = self._get_video_info(url)
            title = self._sanitize_filename(info.get('title', 'video'))
            progress.filename = title
            progress.message = f"正在下载: {title}"
            if progress_callback:
                progress_callback(progress)
            
            # 构建下载命令
            output_template = str(self.output_dir / f"{title}.%(ext)s")
            
            cmd = [
                "yt-dlp",
                "-f", f"bestvideo[height<={max_height}][ext=mp4]+bestaudio[ext=m4a]/best[height<={max_height}][ext=mp4]/best",
                "--merge-output-format", "mp4",
                "-o", output_template,
                "--newline",  # 每行输出进度
                "--no-colors",
                "--user-agent", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "--referer", "https://www.bilibili.com/",
            ]
            
            # Bilibili 需要从浏览器获取 cookies 来绕过防爬虫
            if 'bilibili' in url or 'b23.tv' in url:
                if COOKIES_FILE and Path(COOKIES_FILE).exists():
                    cmd.extend(["--cookies", COOKIES_FILE])
                elif BILIBILI_BROWSER and BILIBILI_BROWSER != "none":
                    cmd.extend(["--cookies-from-browser", BILIBILI_BROWSER])
            
            # 添加字幕下载选项
            if download_subs:
                cmd.extend([
                    "--write-subs",
                    "--write-auto-subs", 
                    "--sub-langs", "en,zh-Hans,zh-Hant,zh",
                    "--convert-subs", "srt"
                ])
            
            cmd.append(url)
            
            # 执行下载
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            for line in process.stdout:
                line = line.strip()
                if not line:
                    continue
                
                # 解析进度
                parsed = self._parse_progress(line)
                if parsed:
                    progress.progress = parsed.get('progress', progress.progress)
                    progress.speed = parsed.get('speed', progress.speed)
                    progress.eta = parsed.get('eta', progress.eta)
                    progress.message = parsed.get('message', progress.message)
                    if progress_callback:
                        progress_callback(progress)
            
            process.wait()
            
            if process.returncode != 0:
                raise Exception("下载失败")
            
            # 查找下载的文件
            result = self._find_downloaded_files(title)
            result.title = title
            result.success = True
            
            progress.status = "done"
            progress.progress = 100
            progress.message = "下载完成！"
            if progress_callback:
                progress_callback(progress)
            
            return result
            
        except Exception as e:
            progress.status = "error"
            progress.message = str(e)
            if progress_callback:
                progress_callback(progress)
            return DownloadResult(success=False, error=str(e))
    
    def _get_video_info(self, url: str) -> Dict[str, Any]:
        """获取视频信息"""
        cmd = [
            "yt-dlp", "-j", "--no-download",
            "--user-agent", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "--referer", "https://www.bilibili.com/",
        ]
        # Bilibili 需要从浏览器获取 cookies
        if 'bilibili' in url or 'b23.tv' in url:
            if COOKIES_FILE and Path(COOKIES_FILE).exists():
                cmd.extend(["--cookies", COOKIES_FILE])
            elif BILIBILI_BROWSER and BILIBILI_BROWSER != "none":
                cmd.extend(["--cookies-from-browser", BILIBILI_BROWSER])
        cmd.append(url)
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"无法获取视频信息: {result.stderr}")
        return json.loads(result.stdout)
    
    def _sanitize_filename(self, filename: str) -> str:
        """清理文件名"""
        # 移除不安全字符
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        # 限制长度
        if len(filename) > 100:
            filename = filename[:100]
        return filename.strip()
    
    def _parse_progress(self, line: str) -> Optional[Dict[str, Any]]:
        """解析 yt-dlp 输出的进度信息"""
        result = {}
        
        # 匹配下载进度: [download]  45.2% of 100.00MiB at 5.00MiB/s ETA 00:10
        match = re.search(r'\[download\]\s+(\d+\.?\d*)%.*?at\s+([\d.]+\w+/s).*?ETA\s+(\S+)', line)
        if match:
            result['progress'] = float(match.group(1))
            result['speed'] = match.group(2)
            result['eta'] = match.group(3)
            result['message'] = f"下载中 {result['progress']:.1f}% - {result['speed']}"
            return result
        
        # 匹配合并状态
        if '[Merger]' in line or 'Merging' in line.lower():
            result['message'] = "正在合并视频和音频..."
            result['progress'] = 95
            return result
        
        # 匹配字幕下载
        if 'subtitle' in line.lower() or 'subs' in line.lower():
            result['message'] = "正在下载字幕..."
            return result
        
        return None
    
    def _find_downloaded_files(self, title: str) -> DownloadResult:
        """查找下载的文件"""
        result = DownloadResult(success=False)
        
        for file in self.output_dir.iterdir():
            if not file.name.startswith(title):
                continue
            
            suffix = file.suffix.lower()
            
            if suffix == '.mp4':
                if result.merged_path is None:
                    result.merged_path = str(file)
            elif suffix in ['.srt', '.vtt', '.ass']:
                result.subtitle_paths.append(str(file))
        
        return result


# 测试代码
if __name__ == "__main__":
    def on_progress(p: DownloadProgress):
        print(f"[{p.status}] {p.progress:.1f}% - {p.message}")
    
    downloader = VideoDownloader()
    # 测试短视频
    result = downloader.download(
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        progress_callback=on_progress
    )
    print(f"结果: {result}")
