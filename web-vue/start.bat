@echo off
chcp 65001 >nul
echo ========================================
echo   基于YOLO姿态识别+AI大模型分析的健身辅助系统
echo ========================================
echo.

echo [1/2] 检查Node.js环境...
node --version
if errorlevel 1 (
    echo [错误] Node.js未安装或未配置到环境变量
    pause
    exit /b 1
)

echo.
echo [2/2] 检查依赖...
if not exist "node_modules" (
    echo [警告] 依赖未安装，正在安装...
    npm install --registry=https://registry.npmmirror.com
)

echo.
echo ========================================
echo   前端开发服务器启动中...
echo   访问地址: http://localhost:3000
echo   后端代理: http://localhost:5041
echo   按 Ctrl+C 停止服务
echo ========================================
echo.

npm run dev

pause
