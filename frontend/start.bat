@echo off
chcp 65001 >nul
echo ========================================
echo   启动租房分析前端服务
echo ========================================
echo.

cd /d "%~dp0"

echo [检查] 检查 node_modules...
if not exist node_modules (
    echo [安装] 正在安装依赖...
    call npm install
)

echo [启动] 正在启动 Vite 开发服务器...
echo [地址] http://localhost:5173
echo.

call npm run dev

pause
