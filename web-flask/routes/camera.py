"""
摄像头实时检测路由
"""
from flask import Blueprint, request
from utils.db import get_db
from utils.response import success, error, bad_request
from utils.jwt_util import login_required
from algo.pose.pose_detector import PoseDetector, ActionCounter
from algo.pose.action_config import is_valid_action_type
from algo.llm.pose_llm_client import PoseLLMClient
from config import FILE_STORE_DIR
import os
import cv2
import uuid
import numpy as np
import base64

camera_bp = Blueprint('camera', __name__, url_prefix='/api/camera')

# 存储会话信息（内存中）
camera_sessions = {}


@camera_bp.route('/sessions', methods=['POST'])
@login_required
def create_session():
    """创建摄像头检测会话"""
    user_id = request.current_user['user_id']
    data = request.json
    
    action_type = data.get('action_type')
    
    if not action_type or not is_valid_action_type(action_type):
        return bad_request("无效的动作类型")
    
    # 生成会话ID
    session_id = str(uuid.uuid4())
    
    # 创建数据库记录
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO camera_session_record (session_id, user_id, action_type, status)
            VALUES (?, ?, ?, 1)
        ''', (session_id, user_id, action_type))
        
        record_id = cursor.lastrowid
    
    # 初始化会话数据
    detector = PoseDetector()
    detector.set_action_type(action_type)
    
    camera_sessions[session_id] = {
        'record_id': record_id,
        'user_id': user_id,
        'action_type': action_type,
        'detector': detector,
        'counter': ActionCounter(action_type),
        'active': True
    }
    
    return success({
        'session_id': session_id,
        'record_id': record_id
    }, "会话创建成功")


@camera_bp.route('/sessions/<session_id>/process-frame', methods=['POST'])
@login_required
def process_frame(session_id):
    """处理单帧图像"""
    user_id = request.current_user['user_id']
    
    # 检查会话
    if session_id not in camera_sessions:
        return error("会话不存在或已过期", code=404)
    
    session = camera_sessions[session_id]
    
    if session['user_id'] != user_id:
        return error("无权访问此会话", code=403)
    
    # 获取帧数据
    data = request.json
    frame_data = data.get('frame')  # base64编码的图像
    
    if not frame_data:
        return bad_request("缺少帧数据")
    
    try:
        # 解码base64图像
        img_data = base64.b64decode(frame_data.split(',')[1] if ',' in frame_data else frame_data)
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # 姿态检测
        detector = session['detector']
        counter = session['counter']
        
        result = detector.detect_pose(frame)
        
        if result['detected']:
            angle = result['angle']
            count, state = counter.update(angle)
            
            # 绘制信息
            annotated_frame = detector.draw_info(
                result['annotated_image'],
                angle,
                count,
                state
            )
            
            # 编码结果图像
            _, buffer = cv2.imencode('.jpg', annotated_frame)
            result_frame = base64.b64encode(buffer).decode('utf-8')
            
            return success({
                'detected': True,
                'angle': angle,
                'count': count,
                'state': state,
                'frame': f"data:image/jpeg;base64,{result_frame}"
            })
        else:
            return success({
                'detected': False,
                'message': '未检测到人体'
            })
            
    except Exception as e:
        return error(f"处理失败: {str(e)}")


@camera_bp.route('/sessions/<session_id>/snapshot', methods=['POST'])
@login_required
def save_snapshot(session_id):
    """保存快照并进行AI分析"""
    user_id = request.current_user['user_id']
    
    # 检查会话
    if session_id not in camera_sessions:
        return error("会话不存在或已过期", code=404)
    
    session = camera_sessions[session_id]
    
    if session['user_id'] != user_id:
        return error("无权访问此会话", code=403)
    
    # 获取图像数据
    data = request.json
    frame_data = data.get('frame')
    
    if not frame_data:
        return bad_request("缺少图像数据")
    
    try:
        # 解码并保存图像
        img_data = base64.b64decode(frame_data.split(',')[1] if ',' in frame_data else frame_data)
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # 保存图像
        file_key = f"snapshot_{uuid.uuid4()}.jpg"
        bucket = 'snapshots'
        bucket_dir = os.path.join(FILE_STORE_DIR, bucket)
        os.makedirs(bucket_dir, exist_ok=True)
        
        image_path = os.path.join(bucket_dir, file_key)
        cv2.imwrite(image_path, frame)
        
        # 创建快照记录
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO camera_snapshot (session_record_id, image_bucket, image_object_key, analysis_status)
                VALUES (?, ?, ?, 0)
            ''', (session['record_id'], bucket, file_key))
            
            snapshot_id = cursor.lastrowid
            
            # 更新会话的快照数量
            cursor.execute('''
                UPDATE camera_session_record
                SET snapshot_count = snapshot_count + 1
                WHERE session_id = ?
            ''', (session_id,))
        
        # 启动AI分析（可以异步处理）
        try:
            llm_client = PoseLLMClient()
            
            # 获取当前角度
            detector = session['detector']
            result = detector.detect_pose(frame)
            angle = result.get('angle', 0)
            
            llm_result = llm_client.analyze_pose(
                image_path,
                session['action_type'],
                angle
            )
            
            is_standard = 1 if llm_result['is_standard'] else 0
            analysis_result = llm_result['analysis']
            
            # 更新快照分析结果
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE camera_snapshot
                    SET analysis_status = 2, is_standard = ?, analysis_result = ?
                    WHERE id = ?
                ''', (is_standard, analysis_result, snapshot_id))
        
        except Exception as e:
            print(f"AI分析错误: {str(e)}")
            # 标记分析失败
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE camera_snapshot
                    SET analysis_status = 3, analysis_result = ?
                    WHERE id = ?
                ''', (f"分析失败: {str(e)}", snapshot_id))
        
        return success({
            'snapshot_id': snapshot_id,
            'image_url': f"/api/file/view/{bucket}/{file_key}"
        }, "快照保存成功")
        
    except Exception as e:
        return error(f"保存失败: {str(e)}")


@camera_bp.route('/sessions/<session_id>/end', methods=['POST'])
@login_required
def end_session(session_id):
    """结束检测会话"""
    user_id = request.current_user['user_id']
    
    # 检查会话
    if session_id not in camera_sessions:
        return error("会话不存在或已过期", code=404)
    
    session = camera_sessions[session_id]
    
    if session['user_id'] != user_id:
        return error("无权访问此会话", code=403)
    
    # 获取最终计数
    final_count = session['counter'].count
    
    # 更新数据库记录
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE camera_session_record
            SET total_count = ?, status = 0, end_time = datetime('now', 'localtime')
            WHERE session_id = ?
        ''', (final_count, session_id))
    
    # 移除会话
    del camera_sessions[session_id]
    
    return success({
        'total_count': final_count
    }, "会话已结束")


@camera_bp.route('/records', methods=['GET'])
@login_required
def get_camera_records():
    """获取摄像头检测记录列表"""
    user_id = request.current_user['user_id']
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    
    offset = (page - 1) * page_size
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 查询总数
        cursor.execute('''
            SELECT COUNT(*) as total FROM camera_session_record WHERE user_id = ?
        ''', (user_id,))
        total = cursor.fetchone()['total']
        
        # 查询列表
        cursor.execute('''
            SELECT * FROM camera_session_record
            WHERE user_id = ?
            ORDER BY id DESC LIMIT ? OFFSET ?
        ''', (user_id, page_size, offset))
        
        records = [dict(row) for row in cursor.fetchall()]
    
    return success({
        'list': records,
        'total': total,
        'page': page,
        'page_size': page_size
    })


@camera_bp.route('/records/<int:record_id>/snapshots', methods=['GET'])
@login_required
def get_session_snapshots(record_id):
    """获取会话的快照列表"""
    user_id = request.current_user['user_id']
    
    # 验证记录所有权
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM camera_session_record WHERE id = ? AND user_id = ?
        ''', (record_id, user_id))
        
        session_record = cursor.fetchone()
        
        if not session_record:
            return error("记录不存在或无权访问", code=404)
        
        # 查询快照列表
        cursor.execute('''
            SELECT * FROM camera_snapshot
            WHERE session_record_id = ?
            ORDER BY id DESC
        ''', (record_id,))
        
        snapshots = [dict(row) for row in cursor.fetchall()]
    
    return success({
        'session': dict(session_record),
        'snapshots': snapshots
    })
