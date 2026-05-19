"""
文件管理路由
"""
from flask import Blueprint, request, send_file
from werkzeug.utils import secure_filename
from utils.response import success, error, bad_request
from utils.jwt_util import login_required
from config import FILE_STORE_DIR, ALLOWED_IMAGE_EXTENSIONS, ALLOWED_VIDEO_EXTENSIONS
import os
import uuid

file_bp = Blueprint('file', __name__, url_prefix='/api/file')


def allowed_file(filename, allowed_extensions):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def generate_file_key(filename):
    """生成文件存储键"""
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    unique_id = str(uuid.uuid4())
    return f"{unique_id}.{ext}" if ext else unique_id


@file_bp.route('/upload/image', methods=['POST'])
@login_required
def upload_image():
    """上传图片"""
    if 'file' not in request.files:
        return bad_request("没有上传文件")
    
    file = request.files['file']
    
    if file.filename == '':
        return bad_request("文件名为空")
    
    if not allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS):
        return bad_request("不支持的图片格式")
    
    # 生成唯一文件名
    file_key = generate_file_key(file.filename)
    bucket = 'images'
    
    # 保存文件
    bucket_dir = os.path.join(FILE_STORE_DIR, bucket)
    os.makedirs(bucket_dir, exist_ok=True)
    
    file_path = os.path.join(bucket_dir, file_key)
    file.save(file_path)
    
    return success({
        'bucket': bucket,
        'object_key': file_key,
        'file_path': file_path
    }, "图片上传成功")


@file_bp.route('/upload/video', methods=['POST'])
@login_required
def upload_video():
    """上传视频"""
    if 'file' not in request.files:
        return bad_request("没有上传文件")
    
    file = request.files['file']
    
    if file.filename == '':
        return bad_request("文件名为空")
    
    if not allowed_file(file.filename, ALLOWED_VIDEO_EXTENSIONS):
        return bad_request("不支持的视频格式")
    
    # 生成唯一文件名
    file_key = generate_file_key(file.filename)
    bucket = 'videos'
    
    # 保存文件
    bucket_dir = os.path.join(FILE_STORE_DIR, bucket)
    os.makedirs(bucket_dir, exist_ok=True)
    
    file_path = os.path.join(bucket_dir, file_key)
    file.save(file_path)
    
    return success({
        'bucket': bucket,
        'object_key': file_key,
        'file_path': file_path
    }, "视频上传成功")


@file_bp.route('/download/<bucket>/<path:object_key>', methods=['GET'])
def download_file(bucket, object_key):
    """下载文件"""
    file_path = os.path.join(FILE_STORE_DIR, bucket, object_key)
    
    if not os.path.exists(file_path):
        return error("文件不存在", code=404)
    
    return send_file(file_path)


@file_bp.route('/view/<bucket>/<path:object_key>', methods=['GET'])
def view_file(bucket, object_key):
    """查看文件（用于图片/视频预览）"""
    file_path = os.path.join(FILE_STORE_DIR, bucket, object_key)
    
    if not os.path.exists(file_path):
        return error("文件不存在", code=404)
    
    return send_file(file_path)
