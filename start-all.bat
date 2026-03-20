@echo off
chcp 65001 >nul
echo ========================================
echo   58同城租房分析系统 - 一键启动
echo ========================================
echo.

echo [步骤1] 启动后端服务...
start "后端服务 - FastAPI" cmd /k "cd /d %~dp0backend && start.bat"

timeout /t 3 /nobreak >nul

echo [步骤2] 启动前端服务...
start "前端服务 - Vue" cmd /k "cd /d %~dp0frontend && start.bat"

echo.
echo ========================================
echo   服务启动完成！
echo ========================================
echo.
echo   后端地址: http://127.0.0.1:8000
echo   后端文档: http://127.0.0.1:8000/docs
echo   前端地址: http://localhost:5173
echo.
echo   按任意键打开前端页面...
pause >nul

start http://localhost:5173
