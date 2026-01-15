# MediaPup 🐶

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/Platform-macOS%20|%20Windows%20|%20Linux-lightgrey" alt="Platform">
</p>

<p align="center">
  <strong>🎬 YouTube & Bilibili 视频下载器</strong><br>
  自动合并视频、音频和字幕，一键导出
</p>

---

## ✨ 功能特性

- 📥 **一键下载** - 粘贴链接即可下载视频
- 🎵 **自动合并** - 自动合并视频流和音频流
- 📝 **字幕支持** - 自动下载并嵌入字幕
- 📊 **实时进度** - Web 界面实时显示下载进度
- 🌐 **多平台支持** - YouTube、Bilibili 等主流视频网站
- 🌍 **多语言** - 支持中文/英文界面切换

## 🚀 快速开始

### 方法一：下载 Release（推荐）

1. 前往 [Releases](../../releases) 页面
2. 下载对应系统的可执行文件
3. 双击运行，浏览器自动打开 `http://localhost:5700`

### 方法二：从源码运行

```bash
# 克隆仓库
git clone https://github.com/berhannnnd/mediapup.git
cd mediapup

# 安装依赖
pip install -r requirements.txt

# 运行
python app.py
```

## 📋 系统要求

- Python 3.8+
- ffmpeg（用于视频处理）

### 安装 ffmpeg

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows (使用 Chocolatey)
choco install ffmpeg
```

## 📸 截图

<p align="center">
  <em>现代深色主题界面</em>
</p>

## 🛠️ 技术栈

- **后端**: Python + Flask
- **下载引擎**: yt-dlp
- **视频处理**: ffmpeg
- **前端**: Vanilla HTML/CSS/JS

## 📝 使用说明

1. 打开浏览器访问 `http://localhost:5700`
2. 粘贴 YouTube 或 Bilibili 视频链接
3. 点击「下载」按钮
4. 等待下载完成，在列表中导出视频

## ⚠️ 免责声明

本工具仅供个人学习和研究使用。

- 请遵守当地法律法规
- 请尊重视频创作者的版权
- 不要将下载的内容用于商业目的
- 作者不对任何滥用行为负责

**Disclaimer**: This tool is for personal and educational use only. Please respect copyright laws and the rights of content creators.

## 📄 License

MIT License © 2025

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/berhannnnd">berhannnnd</a>
</p>
