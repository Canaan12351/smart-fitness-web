#!/bin/bash

# 智能健身辅助系统部署脚本
# 适用于 Linux/macOS 环境

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查命令是否存在
check_command() {
    if ! command -v $1 &> /dev/null; then
        log_error "$1 未安装或未添加到PATH环境变量"
        exit 1
    fi
}

# 检查端口是否被占用
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
        log_warning "端口 $1 已被占用"
        read -p "是否要停止占用该端口的进程? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            lsof -ti:$1 | xargs kill -9
            log_info "已停止占用端口 $1 的进程"
        fi
    fi
}

# 检查环境
check_environment() {
    log_info "检查系统环境..."
    
    # 检查操作系统
    OS=$(uname -s)
    if [[ "$OS" == "Darwin" ]]; then
        log_info "检测到 macOS 系统"
    elif [[ "$OS" == "Linux" ]]; then
        log_info "检测到 Linux 系统"
    else
        log_warning "未识别的操作系统: $OS"
    fi
    
    # 检查Python
    check_command python3
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    log_success "Python 版本: $PYTHON_VERSION"
    
    # 检查pip
    check_command pip3
    log_success "pip3 已安装"
    
    # 检查Node.js
    check_command node
    NODE_VERSION=$(node --version)
    log_success "Node.js 版本: $NODE_VERSION"
    
    # 检查npm
    check_command npm
    NPM_VERSION=$(npm --version)
    log_success "npm 版本: $NPM_VERSION"
    
    log_success "环境检查完成!"
}

# 安装Python依赖
install_python_deps() {
    log_info "安装 Python 依赖..."
    cd web-flask
    
    if [ ! -f "requirements.txt" ]; then
        log_error "requirements.txt 文件不存在"
        exit 1
    fi
    
    # 升级pip
    pip3 install --upgrade pip
    
    # 安装依赖
    pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    
    log_success "Python 依赖安装完成!"
    cd ..
}

# 安装Node.js依赖
install_node_deps() {
    log_info "安装 Node.js 依赖..."
    cd web-vue
    
    if [ ! -f "package.json" ]; then
        log_error "package.json 文件不存在"
        exit 1
    fi
    
    # 安装依赖
    npm install --registry=https://registry.npmmirror.com
    
    log_success "Node.js 依赖安装完成!"
    cd ..
}

# 配置环境变量
setup_environment() {
    log_info "配置环境变量..."
    
    # 检查后端环境配置
    if [ ! -f "web-flask/.env" ]; then
        log_info "创建 .env 文件..."
        cp web-flask/.env.example web-flask/.env
        log_warning "请编辑 web-flask/.env 文件，配置 DASHSCOPE_API_KEY"
    else
        log_info ".env 文件已存在"
    fi
    
    # 检查模型文件
    if [ ! -f "web-flask/weights/yolo11n-pose.pt" ]; then
        log_info "YOLO 模型文件不存在，将在首次运行时自动下载"
    else
        log_success "YOLO 模型文件已存在"
    fi
}

# 初始化数据库
init_database() {
    log_info "初始化数据库..."
    cd web-flask
    
    # 创建数据库目录
    mkdir -p database
    
    # 运行数据库初始化
    python3 -c "
from utils.db import init_database
init_database()
print('数据库初始化完成!')
"
    
    log_success "数据库初始化完成!"
    cd ..
}

# 启动服务
start_services() {
    log_info "启动服务..."
    
    # 检查端口
    check_port 5041
    check_port 3000
    
    # 启动后端服务
    log_info "启动后端服务..."
    cd web-flask
    nohup python3 start_server.py > ../logs/backend.log 2>&1 &
    BACKEND_PID=$!
    cd ..
    echo $BACKEND_PID > backend.pid
    
    # 等待后端启动
    sleep 5
    
    # 启动前端服务
    log_info "启动前端服务..."
    cd web-vue
    nohup npm run dev > ../logs/frontend.log 2>&1 &
    FRONTEND_PID=$!
    cd ..
    echo $FRONTEND_PID > frontend.pid
    
    log_success "服务启动完成!"
}

# 停止服务
stop_services() {
    log_info "停止服务..."
    
    if [ -f "backend.pid" ]; then
        BACKEND_PID=$(cat backend.pid)
        kill -9 $BACKEND_PID 2>/dev/null || true
        rm backend.pid
        log_info "后端服务已停止"
    fi
    
    if [ -f "frontend.pid" ]; then
        FRONTEND_PID=$(cat frontend.pid)
        kill -9 $FRONTEND_PID 2>/dev/null || true
        rm frontend.pid
        log_info "前端服务已停止"
    fi
    
    # 强制停止可能的进程
    pkill -f "python3 start_server.py" 2>/dev/null || true
    pkill -f "npm run dev" 2>/dev/null || true
    
    log_success "所有服务已停止"
}

# 检查服务状态
check_status() {
    log_info "检查服务状态..."
    
    # 检查后端
    if curl -s http://localhost:5041/health > /dev/null 2>&1; then
        log_success "后端服务运行正常 (端口 5041)"
    else
        log_error "后端服务未运行"
    fi
    
    # 检查前端
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        log_success "前端服务运行正常 (端口 3000)"
    else
        log_error "前端服务未运行"
    fi
    
    # 检查进程
    if [ -f "backend.pid" ]; then
        BACKEND_PID=$(cat backend.pid)
        if ps -p $BACKEND_PID > /dev/null 2>&1; then
            log_info "后端进程 PID: $BACKEND_PID"
        else
            log_warning "后端进程已停止"
        fi
    fi
    
    if [ -f "frontend.pid" ]; then
        FRONTEND_PID=$(cat frontend.pid)
        if ps -p $FRONTEND_PID > /dev/null 2>&1; then
            log_info "前端进程 PID: $FRONTEND_PID"
        else
            log_warning "前端进程已停止"
        fi
    fi
}

# 显示帮助信息
show_help() {
    echo "智能健身辅助系统部署脚本"
    echo ""
    echo "用法: $0 [命令]"
    echo ""
    echo "命令:"
    echo "  install     安装依赖并初始化系统"
    echo "  start       启动所有服务"
    echo "  stop        停止所有服务"
    echo "  restart     重启所有服务"
    echo "  status      检查服务状态"
    echo "  logs        查看日志"
    echo "  help        显示帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 install   # 首次部署"
    echo "  $0 start     # 启动服务"
    echo "  $0 stop      # 停止服务"
    echo "  $0 status    # 检查状态"
}

# 查看日志
show_logs() {
    echo "选择要查看的日志:"
    echo "1) 后端日志"
    echo "2) 前端日志"
    echo "3) 所有日志"
    read -p "请选择 (1-3): " choice
    
    case $choice in
        1)
            tail -f logs/backend.log
            ;;
        2)
            tail -f logs/frontend.log
            ;;
        3)
            tail -f logs/backend.log &
            BACKEND_TAIL=$!
            tail -f logs/frontend.log &
            FRONTEND_TAIL=$!
            wait
            ;;
        *)
            log_error "无效选择"
            ;;
    esac
}

# 创建必要目录
create_directories() {
    mkdir -p logs
    mkdir -p backup
    mkdir -p web-flask/database
    mkdir -p web-flask/file_store
    mkdir -p web-flask/temp
    mkdir -p web-flask/weights
}

# 主函数
main() {
    case "$1" in
        "install")
            create_directories
            check_environment
            install_python_deps
            install_node_deps
            setup_environment
            init_database
            log_success "系统安装完成! 运行 '$0 start' 启动服务"
            ;;
        "start")
            create_directories
            start_services
            echo ""
            echo "========================================"
            echo "🎉 智能健身辅助系统启动成功!"
            echo "========================================"
            echo "📱 前端地址: http://localhost:3000"
            echo "🔧 后端地址: http://localhost:5041"
            echo "👤 管理员账号: admin / 123456"
            echo "👤 测试账号:  test / 123456"
            echo "========================================"
            echo "运行 '$0 status' 查看服务状态"
            echo "运行 '$0 logs' 查看实时日志"
            ;;
        "stop")
            stop_services
            ;;
        "restart")
            stop_services
            sleep 2
            start_services
            ;;
        "status")
            check_status
            ;;
        "logs")
            show_logs
            ;;
        "help"|"-h"|"--help"|"")
            show_help
            ;;
        *)
            log_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

# 捕获中断信号
trap 'log_info "收到中断信号，正在停止服务..."; stop_services; exit 0' INT TERM

# 执行主函数
main "$@"