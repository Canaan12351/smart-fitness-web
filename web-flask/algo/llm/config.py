"""
LLM配置模块 - 阿里云百炼Qwen-VL-Plus配置
"""
import os

# 阿里云百炼API配置
# 请在环境变量中设置 DASHSCOPE_API_KEY 或在此处直接配置
DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY', '')

# 模型配置
QWEN_VL_MODEL = 'qwen-vl-plus'

# API配置
API_TIMEOUT = 60  # 超时时间（秒）
MAX_RETRIES = 3   # 最大重试次数
