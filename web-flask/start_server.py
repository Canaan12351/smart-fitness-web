"""
后端服务启动脚本
"""
import os
import sys

def check_environment():
    """检查运行环境"""
    print("\n" + "="*60)
    print("  智能健身辅助系统 - 环境检查")
    print("="*60 + "\n")
    
    # 检查Python版本
    print(f"[OK] Python版本: {sys.version.split()[0]}")
    
    # 检查依赖
    required_packages = [
        'flask', 'flask_cors', 'jwt', 'cv2', 
        'numpy', 'ultralytics', 'dashscope', 'PIL', 'dotenv'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'cv2':
                __import__('cv2')
            elif package == 'PIL':
                __import__('PIL')
            elif package == 'dotenv':
                __import__('dotenv')
            else:
                __import__(package)
            print(f"[OK] {package} 已安装")
        except ImportError:
            print(f"[ERROR] {package} 未安装")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n[警告] 缺少依赖包: {', '.join(missing_packages)}")
        print("请运行: pip install -r requirements.txt")
        return False
    
    # 检查YOLO模型
    from config import YOLO_MODEL_PATH
    if os.path.exists(YOLO_MODEL_PATH):
        model_size = os.path.getsize(YOLO_MODEL_PATH) / (1024 * 1024)
        print(f"[OK] YOLO模型已下载 ({model_size:.2f} MB)")
    else:
        print(f"[ERROR] YOLO模型未找到: {YOLO_MODEL_PATH}")
        return False
    
    # 检查数据库
    from config import DATABASE_PATH
    if os.path.exists(DATABASE_PATH):
        db_size = os.path.getsize(DATABASE_PATH) / 1024
        print(f"[OK] 数据库已初始化 ({db_size:.2f} KB)")
    else:
        print(f"[INFO] 数据库未找到，将自动初始化...")
        from utils.db import init_database
        init_database()
    
    # 检查API密钥
    from config import DASHSCOPE_API_KEY
    if DASHSCOPE_API_KEY and not DASHSCOPE_API_KEY.startswith('your-'):
        print(f"[OK] API密钥已配置: {DASHSCOPE_API_KEY[:20]}...")
    else:
        print("[INFO] API密钥未配置，AI分析功能将不可用")
    
    print("\n[OK] 环境检查完成！\n")
    return True


def start_server():
    """启动Flask服务"""
    if not check_environment():
        print("\n[错误] 环境检查失败，请先完成配置！")
        input("\n按回车键退出...")
        return
    
    print("="*60)
    print("  正在启动服务...")
    print("="*60 + "\n")
    
    # 初始化数据库
    from utils.db import init_database
    print("正在初始化数据库...")
    init_database()
    
    # 创建并运行Flask应用
    from app import create_app
    from config import HOST, PORT, DEBUG
    from routes.websocket import init_socketio
    
    app = create_app()
    
    # 初始化SocketIO
    socketio = init_socketio(app)
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║     智能健身辅助系统 - 后端服务已启动                     ║
╠══════════════════════════════════════════════════════════╣
║  服务地址: http://{HOST}:{PORT}                        ║
║  健康检查: http://{HOST}:{PORT}/health                ║
║  WebSocket服务: ws://{HOST}:{PORT}/socket.io          ║
║  API文档: 请查看项目文档                                 ║
╠══════════════════════════════════════════════════════════╣
║  注意事项:                                               ║
║  1. YOLO模型已就绪: yolo11n-pose.pt (5.97 MB)           ║
║  2. API密钥已配置: sk-4824...3186                       ║
║  3. 默认账号: admin/123456 和 test/123456               ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    # 启动服务
    socketio.run(app, host=HOST, port=PORT, debug=DEBUG, use_reloader=False)


if __name__ == '__main__':
    try:
        start_server()
    except KeyboardInterrupt:
        print("\n\n[!] 服务已停止")
    except Exception as e:
        print(f"\n\n[错误] 服务启动失败: {str(e)}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")
