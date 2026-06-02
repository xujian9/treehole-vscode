@echo off
chcp 65001 >nul
echo ====================================
echo   心语树洞 - 正在启动...
echo ====================================
echo.

cd /d "%~dp0"

echo [1/2] 检查依赖...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
)

echo.
echo [2/2] 启动服务...
echo.
echo ====================================
echo   服务地址: http://localhost:8000
echo   API文档:  http://localhost:8000/docs
echo ====================================
echo.
echo 按 Ctrl+C 可停止服务
echo.

python app_main.py
