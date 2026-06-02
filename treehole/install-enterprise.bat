@echo off
chcp 65001 >nul
echo ============================================
echo   心语树洞企业版 - 一键安装脚本
echo ============================================
echo.

echo [1/4] 安装Python依赖...
pip install -r requirements-enterprise.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo 依赖安装失败！
    pause
    exit /b 1
)
echo 依赖安装完成！
echo.

echo [2/4] 创建上传目录...
if not exist "static\uploads" mkdir static\uploads
echo 上传目录创建完成！
echo.

echo [3/4] 检查MySQL连接...
echo 请确保已安装MySQL并创建数据库 treehole
echo.
pause

echo [4/4] 初始化数据库...
echo 请手动执行: mysql -u root -p treehole ^< migrations\init_mysql.sql
echo.

echo ============================================
echo   安装完成！
echo ============================================
echo.
echo 下一步：
echo 1. 配置 .env 文件（复制 .env.example 为 .env）
echo 2. 初始化MySQL数据库
echo 3. 运行: python start_enterprise.py
echo 4. 访问: http://localhost:8000
echo.
pause
