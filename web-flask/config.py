"""
配置文件
"""
import os
from datetime import timedelta
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 基础路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据库配置
DATABASE_DIR = os.path.join(BASE_DIR, 'database')
os.makedirs(DATABASE_DIR, exist_ok=True)
DATABASE_PATH = os.path.join(DATABASE_DIR, 'fitness.db')

# JWT配置
JWT_SECRET_KEY = 'smart-fitness-jwt-secret-key-2025'
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_DELTA = timedelta(days=7)

# 文件存储配置
FILE_STORE_DIR = os.path.join(BASE_DIR, 'file_store')
TEMP_DIR = os.path.join(BASE_DIR, 'temp')

# 确保目录存在
os.makedirs(FILE_STORE_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# YOLO模型配置
WEIGHTS_DIR = os.path.join(BASE_DIR, 'weights')
YOLO_MODEL_PATH = os.path.join(WEIGHTS_DIR, 'yolo11n-pose.pt')

# 确保权重目录存在
os.makedirs(WEIGHTS_DIR, exist_ok=True)

# 阿里云大模型API配置
DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY', '')

# 阿里云语音API配置
ALIYUN_APP_KEY = os.getenv('ALIYUN_APP_KEY', 'your-aliyun-app-key-here')

# 服务器配置
HOST = '0.0.0.0'
PORT = 5041
DEBUG = True

# 跨域配置
CORS_ORIGINS = ['http://localhost:3000', 'http://127.0.0.1:3000']

# 文件上传配置
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'wmv', 'flv'}
