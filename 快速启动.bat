@echo off
chcp 65001 >nul
color 0A

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║          智能健身辅助系统 - 一键启动脚本                 ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

echo [1/4] 检查环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [✗] Python未安装
    pause
    exit /b 1
)
echo [✓] Python环境正常

node --version >nul 2>&1
if errorlevel 1 (
    echo [✗] Node.js未安装
    pause
    exit /b 1
)
echo [✓] Node.js环境正常

echo.
echo [2/4] 启动后端服务...
start "后端服务 - Flask" /MIN powershell -NoExit -Command "cd '%~dp0web-flask'; python start_server.py"
timeout /t 5 /nobreak >nul
echo [✓] 后端服务已启动 (端口: 5041)

echo.
echo [3/4] 启动前端服务...
start "前端服务 - Vue" powershell -NoExit -Command "cd '%~dp0web-vue'; npm run dev"
timeout /t 3 /nobreak >nul
echo [✓] 前端服务已启动 (端口: 3000)

echo.
echo [4/4] 等待服务就绪...
timeout /t 10 /nobreak >nul

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║                    🎉 启动成功！                         ║
echo ║                                                          ║
echo ╠══════════════════════════════════════════════════════════╣
echo ║                                                          ║
echo ║  前端地址: http://localhost:3000                         ║
echo ║  后端地址: http://localhost:5041                         ║
echo ║                                                          ║
echo ║  默认账号: admin / 123456                                ║
echo ║            test / 123456                                 ║
echo ║                                                          ║
echo ╠══════════════════════════════════════════════════════════╣
echo ║                                                          ║
echo ║  浏览器将自动打开系统页面...                             ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

timeout /t 3 /nobreak >nul
start http://localhost:3000

echo.
echo 按任意键关闭此窗口（服务将在后台继续运行）...
pause >nul
