"""
健康检查路由
"""
from flask import Blueprint
from utils.response import success

health_bp = Blueprint('health', __name__)


@health_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return success({
        'status': 'healthy',
        'service': 'smart-fitness-api'
    }, "服务正常运行")
