"""
JWT工具模块
"""
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request
from config import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRATION_DELTA
from utils.response import unauthorized, forbidden


def generate_token(user_id, username, role):
    """生成JWT Token"""
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role,
        'exp': datetime.utcnow() + JWT_EXPIRATION_DELTA,
        'iat': datetime.utcnow()
    }
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return token


def verify_token(token):
    """验证JWT Token"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def get_token_from_request():
    """从请求头中获取Token"""
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        return None
    
    return parts[1]


def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = get_token_from_request()
        if not token:
            return unauthorized("请先登录")
        
        payload = verify_token(token)
        if not payload:
            return unauthorized("登录已过期，请重新登录")
        
        # 将用户信息添加到请求上下文
        request.current_user = payload
        return f(*args, **kwargs)
    
    return decorated_function


def admin_required(f):
    """管理员权限验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = get_token_from_request()
        if not token:
            return unauthorized("请先登录")
        
        payload = verify_token(token)
        if not payload:
            return unauthorized("登录已过期，请重新登录")
        
        if payload.get('role') != 1:
            return forbidden("需要管理员权限")
        
        # 将用户信息添加到请求上下文
        request.current_user = payload
        return f(*args, **kwargs)
    
    return decorated_function
