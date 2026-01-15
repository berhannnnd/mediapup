#!/bin/bash

# YouTube视频下载脚本
# 使用yt-dlp下载1080p视频

# 检查yt-dlp是否已安装
if ! command -v yt-dlp &> /dev/null; then
    echo "yt-dlp 未安装，正在安装..."
    pip install yt-dlp
fi

# 视频URL列表
URLS=(
    "https://www.youtube.com/watch?v=qmGu9okiICU"
    "https://www.youtube.com/watch?v=zwfE6J2BIR4"
    "https://www.bilibili.com/video/BV1ju4y1e7Em/?vd_source=f46fea8573435045fc019e00bcce130e"
)

# 下载目录
OUTPUT_DIR="$(dirname "$0")/downloads"
mkdir -p "$OUTPUT_DIR"

echo "开始下载视频到: $OUTPUT_DIR"
echo "========================================"

for url in "${URLS[@]}"; do
    echo "正在下载: $url"
    yt-dlp \
        -f "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best" \
        --merge-output-format mp4 \
        -o "$OUTPUT_DIR/%(title)s.%(ext)s" \
        "$url"
    
    if [ $? -eq 0 ]; then
        echo "✅ 下载完成: $url"
    else
        echo "❌ 下载失败: $url"
    fi
    echo "----------------------------------------"
done

echo "========================================"
echo "所有下载任务已完成！"
echo "文件保存在: $OUTPUT_DIR"
