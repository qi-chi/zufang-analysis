@echo off
chcp 65001 >nul
title 58同城租房分析 - 后端服务

echo ========================================
echo   58同城租房分析 - 后端服务启动
echo ========================================
echo.

cd /d "%~dp0"

echo [检查] Python 环境...
python --version 2>nul
if errorlevel 1 (
    echo [错误] 未找到 Python,请先安装 Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo.
echo [检查] 依赖安装...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo [安装] 正在安装依赖...
    pip install fastapi uvicorn httpx pydantic
)

echo.
echo [检查] .env 配置文件...
if not exist .env (
    echo [警告] 未找到 .env 文件，正在创建...
    (
        echo # 大模型API配置
        echo LLM_API_KEY=your_api_key_here
        echo LLM_BASE_URL=https://api.deepseek.com
        echo LLM_MODEL=deepseek-chat
    ) > .env
    echo.
    echo [重要] 请编辑 .env 文件，填写你的 API 密钥！
    echo 文件位置: %~dp0.env
    echo.
    notepad .env
)

echo.
echo ========================================
echo   服务启动中...
echo ========================================
echo   地址: http://127.0.0.1:8000
echo   文档: http://127.0.0.1:8000/docs
echo ========================================
echo.

python -m uvicorn main:app --reload --port 8000

pause
