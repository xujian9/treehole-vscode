#!/usr/bin/env python3
"""
一键启动脚本：安装依赖并启动树洞服务
"""
import subprocess
import sys
import os

def run(cmd, desc=""):
    print(f"\n>>> {desc or cmd}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"命令执行失败: {cmd}")
        sys.exit(1)

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    print("=" * 50)
    print("  心语树洞 - 一键启动")
    print("=" * 50)

    # 安装依赖
    run(f"{sys.executable} -m pip install -r requirements.txt", "正在安装依赖...")

    # 启动服务
    print("\n>>> 启动服务中...")
    print("  访问地址: http://127.0.0.1:8000")
    print("  按 Ctrl+C 停止服务\n")

    subprocess.run([sys.executable, "-m", "uvicorn", "app_main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])
