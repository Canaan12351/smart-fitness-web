"""
智能健身辅助系统 - Flask主应用
"""
from flask import Flask
from flask_cors import CORS
from config import HOST, PORT, DEBUG, CORS_ORIGINS, MAX_CONTENT_LENGTH
from utils.db import init_database
from routes.health import health_bp
from routes.user import user_bp
from routes.fitness import fitness_bp
from routes.file import file_bp
from routes.image import image_bp
from routes.video import video_bp
from routes.camera import camera_bp
from routes.voice import voice_bp
from routes.websocket import init_socketio


def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    
    # 配置
    app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
    app.config['JSON_AS_ASCII'] = False  # 支持中文JSON
    
    # 跨域配置
    CORS(app, origins=CORS_ORIGINS, supports_credentials=True)
    
    # 注册蓝图
    app.register_blueprint(health_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(fitness_bp)
    app.register_blueprint(file_bp)
    app.register_blueprint(image_bp)
    app.register_blueprint(video_bp)
    app.register_blueprint(camera_bp)
    app.register_blueprint(voice_bp)
    
    return app


if __name__ == '__main__':
    # 初始化数据库
    print("正在初始化数据库...")
    init_database()
    
    # 创建应用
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
║  1. 请确保已安装 yolo11n-pose.pt 模型文件                ║
║  2. 请配置 DASHSCOPE_API_KEY 环境变量                    ║
║  3. 请配置 ALIYUN_APP_KEY 环境变量                        ║
║  4. 默认账号: admin/123456 和 test/123456               ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    # 启动服务
    socketio.run(app, host=HOST, port=PORT, debug=DEBUG)
