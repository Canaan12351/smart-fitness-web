"""
响应格式化工具
"""
from flask import jsonify


def success(data=None, message="操作成功"):
    """成功响应"""
    return jsonify({
        'code': 200,
        'message': message,
        'data': data
    })


def error(message="操作失败", code=500, data=None):
    """错误响应"""
    return jsonify({
        'code': code,
        'message': message,
        'data': data
    }), code if code >= 400 else 200


def unauthorized(message="未授权访问"):
    """未授权响应"""
    return error(message=message, code=401)


def forbidden(message="权限不足"):
    """禁止访问响应"""
    return error(message=message, code=403)


def not_found(message="资源不存在"):
    """资源不存在响应"""
    return error(message=message, code=404)


def bad_request(message="请求参数错误"):
    """错误请求响应"""
    return error(message=message, code=400)
