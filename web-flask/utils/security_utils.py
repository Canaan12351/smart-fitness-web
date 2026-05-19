"""
安全工具模块
"""
import hashlib
import re


def md5_encrypt(text):
    """MD5加密"""
    return hashlib.md5(text.encode()).hexdigest()


def validate_username(username):
    """验证用户名格式"""
    if not username or len(username) < 3 or len(username) > 50:
        return False, "用户名长度应在3-50个字符之间"
    
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "用户名只能包含字母、数字和下划线"
    
    return True, ""


def validate_password(password):
    """验证密码格式"""
    if not password or len(password) < 6:
        return False, "密码长度至少为6个字符"
    
    return True, ""


def validate_email(email):
    """验证邮箱格式"""
    if not email:
        return True, ""
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "邮箱格式不正确"
    
    return True, ""


def validate_phone(phone):
    """验证手机号格式"""
    if not phone:
        return True, ""
    
    pattern = r'^1[3-9]\d{9}$'
    if not re.match(pattern, phone):
        return False, "手机号格式不正确"
    
    return True, ""
