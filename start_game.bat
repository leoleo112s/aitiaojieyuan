@echo off
echo 🎮 提示词攻防战 - Prompt Attack Game
echo ======================================
echo.

echo 📦 检查依赖...
pip install -q -r requirements.txt

echo 🚀 启动游戏服务器...
echo.
echo 📡 游戏地址: http://localhost:5000
echo 按 Ctrl+C 停止服务器
echo.

cd backend
python app.py
