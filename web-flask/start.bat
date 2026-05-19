@echo off
chcp 65001 >nul
echo ========================================
echo   智能健身辅助系统 - 后端启动脚本
echo ========================================
echo.

echo [1/3] 检查环境...
python --version
if errorlevel 1 (
    echo [错误] Python未安装或未配置到环境变量
    pause
    exit /b 1
)

echo.
echo [2/3] 检查依赖...
python -c "import flask" 2>nul
if errorlevel 1 (
    echo [警告] 依赖未安装，正在安装...
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo.
echo [3/3] 启动服务...
echo.
echo ========================================
echo   服务已启动！
echo   访问地址: http://localhost:5040
echo   Swagger文档: http://localhost:5040/api/docs
echo   按 Ctrl+C 停止服务
echo ========================================
echo.

python start_server.py

pause
