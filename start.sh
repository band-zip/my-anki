#!/bin/bash

# My Anki 启动脚本

echo "🚀 启动 My Anki..."
echo ""

# 检查依赖
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python 3"
    exit 1
fi

# 检查是否安装了依赖
if ! python3 -c "import fastapi" &> /dev/null; then
    echo "📦 正在安装依赖..."
    pip3 install -r requirements.txt
    echo ""
fi

# 启动服务
cd backend
echo "✅ 服务启动中..."
echo "📍 访问地址: http://127.0.0.1:8000"
echo "💾 数据库位置: ~/Documents/my_anki/my_anki.db"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

python3 main.py
