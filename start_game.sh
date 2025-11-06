#!/bin/bash

echo "🎮 提示词攻防战 - Prompt Attack Game"
echo "======================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误：未找到Python3，请先安装Python 3.7+"
    exit 1
fi

echo "📦 检查依赖..."
pip3 install -q -r requirements.txt

echo "🚀 启动游戏服务器..."
echo ""
echo "📡 游戏地址: http://localhost:5000"
echo "按 Ctrl+C 停止服务器"
echo ""

cd backend && python3 app.py
