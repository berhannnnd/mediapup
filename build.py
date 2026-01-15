#!/usr/bin/env python3
"""
MediaPup 🐶 - 本地打包脚本
使用 PyInstaller 打包成单文件可执行程序
"""

import subprocess
import sys
import platform
from pathlib import Path


def build():
    """执行打包"""
    system = platform.system().lower()
    
    # 确定输出名称
    if system == "windows":
        output_name = "mediapup.exe"
    elif system == "darwin":
        output_name = "mediapup-macos"
    else:
        output_name = "mediapup-linux"
    
    print("=" * 50)
    print(f"🐶 MediaPup 打包工具")
    print(f"目标平台: {system}")
    print(f"输出文件: {output_name}")
    print("=" * 50)
    
    # 检查 PyInstaller
    try:
        import PyInstaller
    except ImportError:
        print("正在安装 PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
    
    # 构建命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--name", output_name,
        "--add-data", f"templates{':' if system != 'windows' else ';'}templates",
        "--add-data", f"static{':' if system != 'windows' else ';'}static",
        "--hidden-import=flask",
        "--hidden-import=yt_dlp",
        "--clean",
        "app.py"
    ]
    
    print("\n执行命令:")
    print(" ".join(cmd))
    print()
    
    # 执行打包
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        output_path = Path("dist") / output_name
        print("\n" + "=" * 50)
        print(f"✅ 打包成功！")
        print(f"📦 输出文件: {output_path}")
        print(f"📏 文件大小: {output_path.stat().st_size / 1024 / 1024:.1f} MB")
        print("=" * 50)
    else:
        print("\n❌ 打包失败")
        sys.exit(1)


if __name__ == "__main__":
    build()
