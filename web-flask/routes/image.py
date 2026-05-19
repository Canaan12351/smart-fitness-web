"""
图片动作分析路由
"""
from flask import Blueprint, request
from werkzeug.utils import secure_filename
from utils.db import get_db
from utils.response import success, error, bad_request
from utils.jwt_util import login_required
from config import FILE_STORE_DIR, TEMP_DIR, ALLOWED_IMAGE_EXTENSIONS
from algo.pose.pose_detector import PoseDetector
from algo.pose.action_config import is_valid_action_type
from algo.llm.pose_llm_client import PoseLLMClient
import os
import cv2
import uuid

image_bp = Blueprint('image', __name__, url_prefix='/api/image')


@image_bp.route('/analyze', methods=['POST'])
@login_required
def analyze_image():
    """分析图片中的健身动作"""
    user_id = request.current_user['user_id']
    
    # 检查文件
    if 'file' not in request.files:
        return bad_request("没有上传图片文件")
    
    file = request.files['file']
    action_type = request.form.get('action_type')
    use_llm = request.form.get('use_llm', 'false').lower() == 'true'
    
    if not action_type or not is_valid_action_type(action_type):
        return bad_request("无效的动作类型")
    
    # 保存原始图片
    file_key = f"{uuid.uuid4()}.jpg"
    bucket = 'images'
    bucket_dir = os.path.join(FILE_STORE_DIR, bucket)
    os.makedirs(bucket_dir, exist_ok=True)
    
    original_path = os.path.join(bucket_dir, file_key)
    file.save(original_path)
    
    try:
        # 创建数据库记录
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO image_record (user_id, action_type, original_bucket, original_object_key, 
                                         status, progress)
                VALUES (?, ?, ?, ?, 1, 0)
            ''', (user_id, action_type, bucket, file_key))
            
            record_id = cursor.lastrowid
        
        # 姿态检测
        detector = PoseDetector()
        detector.set_action_type(action_type)
        
        result = detector.detect_pose(original_path)
        
        if not result['detected']:
            # 更新记录为失败
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE image_record 
                    SET status = 3, progress = 100, error_message = '未检测到人体'
                    WHERE id = ?
                ''', (record_id,))
            
            return error("未检测到人体姿态，请确保图片中有清晰的人体")
        
        angle = result['angle']
        annotated_image = result['annotated_image']
        
        # 保存结果图片
        result_key = f"result_{file_key}"
        result_path = os.path.join(bucket_dir, result_key)
        
        # 绘制信息
        annotated_with_info = detector.draw_info(annotated_image, angle)
        cv2.imwrite(result_path, annotated_with_info)
        
        # 判断姿态状态
        config = detector.action_config
        if angle < config['down_threshold']:
            pose_state = 'down'
            pose_message = '动作处于下降位置'
        elif angle > config['up_threshold']:
            pose_state = 'up'
            pose_message = '动作处于上升位置'
        else:
            pose_state = 'middle'
            pose_message = '动作处于中间位置'
        
        # 初始化LLM分析结果
        llm_analysis = None
        is_standard = None
        
        # 如果启用LLM分析
        if use_llm:
            try:
                llm_client = PoseLLMClient()
                llm_result = llm_client.analyze_pose(original_path, action_type, angle)
                llm_analysis = llm_result['analysis']
                is_standard = 1 if llm_result['is_standard'] else 0
            except Exception as e:
                print(f"LLM分析错误: {str(e)}")
                llm_analysis = f"AI分析失败: {str(e)}"
        
        # 更新数据库记录
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE image_record
                SET result_bucket = ?, result_object_key = ?, pose_state = ?, pose_angle = ?,
                    pose_message = ?, status = 2, progress = 100, is_standard = ?, 
                    llm_analysis_result = ?
                WHERE id = ?
            ''', (bucket, result_key, pose_state, angle, pose_message, is_standard, 
                  llm_analysis, record_id))
        
        return success({
            'record_id': record_id,
            'angle': angle,
            'pose_state': pose_state,
            'pose_message': pose_message,
            'original_image': f"/api/file/view/{bucket}/{file_key}",
            'result_image': f"/api/file/view/{bucket}/{result_key}",
            'is_standard': is_standard,
            'llm_analysis': llm_analysis
        }, "图片分析完成")
        
    except Exception as e:
        # 更新记录为失败
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE image_record
                SET status = 3, progress = 100, error_message = ?
                WHERE id = ?
            ''', (str(e), record_id))
        
        return error(f"分析失败: {str(e)}")


@image_bp.route('/records', methods=['GET'])
@login_required
def get_image_records():
    """获取图片分析记录列表"""
    user_id = request.current_user['user_id']
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    action_type = request.args.get('action_type')
    
    offset = (page - 1) * page_size
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        where_clause = "WHERE user_id = ?"
        params = [user_id]
        
        if action_type:
            where_clause += " AND action_type = ?"
            params.append(action_type)
        
        # 查询总数
        cursor.execute(f"SELECT COUNT(*) as total FROM image_record {where_clause}", params)
        total = cursor.fetchone()['total']
        
        # 查询列表
        cursor.execute(f'''
            SELECT * FROM image_record {where_clause}
            ORDER BY id DESC LIMIT ? OFFSET ?
        ''', params + [page_size, offset])
        
        records = []
        for row in cursor.fetchall():
            record = dict(row)
            records.append(record)
    
    return success({
        'list': records,
        'total': total,
        'page': page,
        'page_size': page_size
    })


@image_bp.route('/records/<int:record_id>', methods=['GET'])
@login_required
def get_image_record(record_id):
    """获取图片分析记录详情"""
    user_id = request.current_user['user_id']
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM image_record
            WHERE id = ? AND user_id = ?
        ''', (record_id, user_id))
        
        record = cursor.fetchone()
        
        if not record:
            return error("记录不存在或无权访问", code=404)
        
        record_dict = dict(record)
    
    return success(record_dict)
