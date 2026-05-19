@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 智能健身辅助系统部署脚本 - Windows版本
:: 使用方法: deploy.bat [install|start|stop|restart|status|logs|help]

:: 颜色定义
set "RED=[91m"
set "GREEN=[92m"
set "YELLOW=[93m"
set "BLUE=[94m"
set "NC=[0m"

:: 日志函数
:log_info
echo %BLUE%[INFO]%NC% %~1
goto :eof

:log_success
echo %GREEN%[SUCCESS]%NC% %~1
goto :eof

:log_warning
echo %YELLOW%[WARNING]%NC% %~1
goto :eof

:log_error
echo %RED%[ERROR]%NC% %~1
goto :eof

:: 检查命令是否存在
:check_command
where %1 >nul 2>&1
if %errorlevel% neq 0 (
    call :log_error "%1 未安装或未添加到PATH环境变量"
    exit /b 1
)
goto :eof

:: 检查端口是否被占用
:check_port
netstat -ano | findstr ":%1" >nul 2>&1
if %errorlevel% equ 0 (
    call :log_warning "端口 %1 已被占用"
    set /p choice="是否要停止占用该端口的进程? (y/n): "
    if /i "!choice!"=="y" (
        for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%1"') do (
            taskkill /PID %%a /F >nul 2>&1
        )
        call :log_info "已停止占用端口 %1 的进程"
    )
)
goto :eof

:: 检查环境
:check_environment
call :log_info "检查系统环境..."

:: 检查Python
call :check_command python
for /f "tokens=2" %%a in ('python --version 2^>^&1') do set PYTHON_VERSION=%%a
call :log_success "Python 版本: %PYTHON_VERSION%"

:: 检查pip
call :check_command pip
call :log_success "pip 已安装"

:: 检查Node.js
call :check_command node
for /f "tokens=*" %%a in ('node --version') do set NODE_VERSION=%%a
call :log_success "Node.js 版本: %NODE_VERSION%"

:: 检查npm
call :check_command npm
for /f "tokens=*" %%a in ('npm --version') do set NPM_VERSION=%%a
call :log_success "npm 版本: %NPM_VERSION%"

call :log_success "环境检查完成!"
goto :eof

:: 安装Python依赖
:install_python_deps
call :log_info "安装 Python 依赖..."
cd web-flask

if not exist "requirements.txt" (
    call :log_error "requirements.txt 文件不存在"
    exit /b 1
)

:: 升级pip
python -m pip install --upgrade pip

:: 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

call :log_success "Python 依赖安装完成!"
cd ..
goto :eof

:: 安装Node.js依赖
:install_node_deps
call :log_info "安装 Node.js 依赖..."
cd web-vue

if not exist "package.json" (
    call :log_error "package.json 文件不存在"
    exit /b 1
)

:: 安装依赖
npm install --registry=https://registry.npmmirror.com

call :log_success "Node.js 依赖安装完成!"
cd ..
goto :eof

:: 配置环境变量
:setup_environment
call :log_info "配置环境变量..."

:: 检查后端环境配置
if not exist "web-flask\.env" (
    call :log_info "创建 .env 文件..."
    copy "web-flask\.env.example" "web-flask\.env" >nul
    call :log_warning "请编辑 web-flask\.env 文件，配置 DASHSCOPE_API_KEY"
) else (
    call :log_info ".env 文件已存在"
)

:: 检查模型文件
if not exist "web-flask\weights\yolo11n-pose.pt" (
    call :log_info "YOLO 模型文件不存在，将在首次运行时自动下载"
) else (
    call :log_success "YOLO 模型文件已存在"
)
goto :eof

:: 初始化数据库
:init_database
call :log_info "初始化数据库..."
cd web-flask

:: 创建数据库目录
if not exist "database" mkdir database

:: 运行数据库初始化
python -c "from utils.db import init_database; init_database(); print('数据库初始化完成!')"

call :log_success "数据库初始化完成!"
cd ..
goto :eof

:: 创建必要目录
:create_directories
if not exist "logs" mkdir logs
if not exist "backup" mkdir backup
if not exist "web-flask\database" mkdir web-flask\database
if not exist "web-flask\file_store" mkdir web-flask\file_store
if not exist "web-flask\temp" mkdir web-flask\temp
if not exist "web-flask\weights" mkdir web-flask\weights
goto :eof

:: 启动服务
:start_services
call :log_info "启动服务..."

:: 检查端口
call :check_port 5041
call :check_port 3000

:: 启动后端服务
call :log_info "启动后端服务..."
cd web-flask
start "后端服务" /MIN cmd /k "python start_server.py"
cd ..

:: 等待后端启动
timeout /t 5 /nobreak >nul

:: 启动前端服务
call :log_info "启动前端服务..."
cd web-vue
start "前端服务" /MIN cmd /k "npm run dev"
cd ..

call :log_success "服务启动完成!"
goto :eof

:: 停止服务
:stop_services
call :log_info "停止服务..."

:: 强制停止相关进程
taskkill /f /im python.exe /fi "WINDOWTITLE eq 后端服务*" 2>nul
taskkill /f /im node.exe /fi "WINDOWTITLE eq 前端服务*" 2>nul

:: 强制停止可能的进程
for /f "tokens=2" %%a in ('tasklist /fi "imagename eq python.exe" /fo table ^| findstr "start_server.py"') do (
    taskkill /PID %%a /F 2>nul
)

for /f "tokens=2" %%a in ('tasklist /fi "imagename eq node.exe" /fo table ^| findstr "npm run dev"') do (
    taskkill /PID %%a /F 2>nul
)

call :log_success "所有服务已停止"
goto :eof

:: 检查服务状态
:check_status
call :log_info "检查服务状态..."

:: 检查后端
powershell -Command "try { Invoke-WebRequest -Uri 'http://localhost:5041/health' -UseBasicParsing -TimeoutSec 5 | Out-Null; exit 0 } catch { exit 1 }"
if %errorlevel% equ 0 (
    call :log_success "后端服务运行正常 (端口 5041)"
) else (
    call :log_error "后端服务未运行"
)

:: 检查前端
powershell -Command "try { Invoke-WebRequest -Uri 'http://localhost:3000' -UseBasicParsing -TimeoutSec 5 | Out-Null; exit 0 } catch { exit 1 }"
if %errorlevel% equ 0 (
    call :log_success "前端服务运行正常 (端口 3000)"
) else (
    call :log_error "前端服务未运行"
)

:: 显示进程信息
echo.
echo 活跃进程:
tasklist /fi "imagename eq python.exe" | findstr python.exe
tasklist /fi "imagename eq node.exe" | findstr node.exe
goto :eof

:: 查看日志
:show_logs
echo 选择要查看的日志:
echo 1) 后端日志
echo 2) 前端日志
echo 3) 所有日志
set /p choice="请选择 (1-3): "

if "%choice%"=="1" (
    if exist "logs\backend.log" (
        type logs\backend.log
    ) else (
        call :log_error "后端日志文件不存在"
    )
) else if "%choice%"=="2" (
    if exist "logs\frontend.log" (
        type logs\frontend.log
    ) else (
        call :log_error "前端日志文件不存在"
    )
) else if "%choice%"=="3" (
    echo === 后端日志 ===
    if exist "logs\backend.log" type logs\backend.log
    echo.
    echo === 前端日志 ===
    if exist "logs\frontend.log" type logs\frontend.log
) else (
    call :log_error "无效选择"
)
goto :eof

:: 显示帮助信息
:show_help
echo 智能健身辅助系统部署脚本
echo.
echo 用法: %~nx0 [命令]
echo.
echo 命令:
echo   install     安装依赖并初始化系统
echo   start       启动所有服务
echo   stop        停止所有服务
echo   restart     重启所有服务
echo   status      检查服务状态
echo   logs        查看日志
echo   help        显示帮助信息
echo.
echo 示例:
echo   %~nx0 install   # 首次部署
echo   %~nx0 start     # 启动服务
echo   %~nx0 stop      # 停止服务
echo   %~nx0 status    # 检查状态
goto :eof

:: 主函数
:main
set "COMMAND=%1"

if "%COMMAND%"=="" set "COMMAND=help"

if "%COMMAND%"=="install" (
    call :create_directories
    call :check_environment
    call :install_python_deps
    call :install_node_deps
    call :setup_environment
    call :init_database
    call :log_success "系统安装完成! 运行 '%~nx0 start' 启动服务"
) else if "%COMMAND%"=="start" (
    call :create_directories
    call :start_services
    echo.
    echo ========================================
    echo 🎉 智能健身辅助系统启动成功!
    echo ========================================
    echo 📱 前端地址: http://localhost:3000
    echo 🔧 后端地址: http://localhost:5041
    echo 👤 管理员账号: admin / 123456
    echo 👤 测试账号:  test / 123456
    echo ========================================
    echo 运行 '%~nx0 status' 查看服务状态
    echo 运行 '%~nx0 logs' 查看日志
) else if "%COMMAND%"=="stop" (
    call :stop_services
) else if "%COMMAND%"=="restart" (
    call :stop_services
    timeout /t 2 /nobreak >nul
    call :start_services
) else if "%COMMAND%"=="status" (
    call :check_status
) else if "%COMMAND%"=="logs" (
    call :show_logs
) else if "%COMMAND%"=="help" (
    call :show_help
) else (
    call :log_error "未知命令: %COMMAND%"
    call :show_help
    exit /b 1
)

goto :eof

:: 调用主函数
call :main %*