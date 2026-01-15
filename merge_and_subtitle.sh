#!/bin/bash

# 合并视频和音频，并下载字幕

cd "$(dirname "$0")/downloads"

echo "=========================================="
echo "开始合并视频和音频..."
echo "=========================================="

# 视频1: I-X Seminar
echo "合并视频1: I-X Seminar..."
ffmpeg -i "I-X Seminar： Formulating and Evaluating Language Agents with Shunyu Yao.f136.mp4" \
       -i "I-X Seminar： Formulating and Evaluating Language Agents with Shunyu Yao.f140.m4a" \
       -c:v copy -c:a aac \
       "I-X Seminar - Language Agents with Shunyu Yao.mp4" -y

# 视频2: PhD Defense
echo "合并视频2: PhD Defense..."
ffmpeg -i "Language Agents (Shunyu Yao PhD Defense).f137.mp4" \
       -i "Language Agents (Shunyu Yao PhD Defense).f140.m4a" \
       -c:v copy -c:a aac \
       "Language Agents - Shunyu Yao PhD Defense.mp4" -y

# 视频3: 中文视频
echo "合并视频3: 中文视频..."
ffmpeg -i "姚顺雨-从语言模型到语言智能体（From Language Models to Language Agents）.f30080.mp4" \
       -i "姚顺雨-从语言模型到语言智能体（From Language Models to Language Agents）.f30280.m4a" \
       -c:v copy -c:a aac \
       "姚顺雨-从语言模型到语言智能体.mp4" -y

echo "✅ 所有视频合并完成！"
echo ""

echo "=========================================="
echo "开始下载字幕..."
echo "=========================================="

cd "$(dirname "$0")"

# 下载英文视频的字幕（中英双语）
echo "下载视频1字幕..."
yt-dlp --write-subs --write-auto-subs --sub-langs "en,zh-Hans,zh-Hant" --skip-download \
       -o "downloads/I-X Seminar - Language Agents with Shunyu Yao.%(ext)s" \
       "https://www.youtube.com/watch?v=qmGu9okiICU"

echo "下载视频2字幕..."
yt-dlp --write-subs --write-auto-subs --sub-langs "en,zh-Hans,zh-Hant" --skip-download \
       -o "downloads/Language Agents - Shunyu Yao PhD Defense.%(ext)s" \
       "https://www.youtube.com/watch?v=zwfE6J2BIR4"

echo ""
echo "=========================================="
echo "✅ 全部完成！"
echo "合并后的视频保存在 downloads 目录"
echo "=========================================="
