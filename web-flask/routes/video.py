"""
视频动作分析路由
"""
from flask import Blueprint, request
from utils.db import get_db
from utils.response import success, error, bad_request
from utils.jwt_util import login_required
from config import FILE_STORE_DIR, ALLOWED_VIDEO_EXTENSIONS
from algo.pose.pose_detector import PoseDetector, ActionCounter
from algo.pose.action_config import is_valid_action_type
import os
import cv2
import uuid
import threading

video_bp = Blueprint('video', __name__, url_prefix='/api/video')


def process_video_task(record_id, video_path, action_type, frame_interval):
    """视频处理任务（后台执行）"""
    try:
        # 更新状态为处理中
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE video_record SET status = 1, progress = 0 WHERE id = ?
            ''', (record_id,))
        
        # 初始化检测器和计数器
        detector = PoseDetector()
        detector.set_action_type(action_type)
        counter = ActionCounter(action_type)
        
        # 打开视频
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise Exception("无法打开视频文件")
        
        # 获取视频信息
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # 更新总帧数
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE video_record SET total_frames = ? WHERE id = ?
            ''', (total_frames, record_id))
        
        # 准备输出视频
        result_key = f"result_{os.path.basename(video_path)}"
        result_path = os.path.join(os.path.dirname(video_path), result_key)
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(result_path, fourcc, fps, (width, height))
        
        frame_idx = 0
        processed_count = 0
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # 按帧间隔处理
            if frame_idx % frame_interval == 0:
                # 姿态检测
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
                    
                    out.write(annotated_frame)
                else:
                    out.write(frame)
                
                processed_count += 1
                
                # 更新进度
                progress = int((frame_idx / total_frames) * 100)
                with get_db() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        UPDATE video_record 
                        SET progress = ?, processed_frames = ?
                        WHERE id = ?
                    ''', (progress, processed_count, record_id))
            else:
                out.write(frame)
            
            frame_idx += 1
        
        # 释放资源
        cap.release()
        out.release()
        
        # 更新结果
        bucket = os.path.basename(os.path.dirname(video_path))
        
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE video_record
                SET result_bucket = ?, result_object_key = ?, action_count = ?,
                    status = 2, progress = 100
                WHERE id = ?
            ''', (bucket, result_key, counter.count, record_id))
        
        print(f"视频处理完成: record_id={record_id}, count={counter.count}")
        
    except Exception as e:
        print(f"视频处理错误: {str(e)}")
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE video_record
                SET status = 3, progress = 100, error_message = ?
                WHERE id = ?
            ''', (str(e), record_id))


@video_bp.route('/analyze', methods=['POST'])
@login_required
def analyze_video():
    """分析视频中的健身动作"""
    user_id = request.current_user['user_id']
    
    # 检查文件
    if 'file' not in request.files:
        return bad_request("没有上传视频文件")
    
    file = request.files['file']
    action_type = request.form.get('action_type')
    frame_interval = int(request.form.get('frame_interval', 1))
    
    if not action_type or not is_valid_action_type(action_type):
        return bad_request("无效的动作类型")
    
    # 保存视频文件
    file_key = f"{uuid.uuid4()}.mp4"
    bucket = 'videos'
    bucket_dir = os.path.join(FILE_STORE_DIR, bucket)
    os.makedirs(bucket_dir, exist_ok=True)
    
    video_path = os.path.join(bucket_dir, file_key)
    file.save(video_path)
    
    # 创建数据库记录
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO video_record (user_id, action_type, original_bucket, original_object_key,
                                     frame_interval, status, progress)
            VALUES (?, ?, ?, ?, ?, 0, 0)
        ''', (user_id, action_type, bucket, file_key, frame_interval))
        
        record_id = cursor.lastrowid
    
    # 启动后台处理任务
    thread = threading.Thread(
        target=process_video_task,
        args=(record_id, video_path, action_type, frame_interval)
    )
    thread.daemon = True
    thread.start()
    
    return success({
        'record_id': record_id,
        'message': '视频正在处理中，请稍后查询结果'
    }, "视频上传成功，开始分析")


@video_bp.route('/records', methods=['GET'])
@login_required
def get_video_records():
    """获取视频分析记录列表"""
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
        cursor.execute(f"SELECT COUNT(*) as total FROM video_record {where_clause}", params)
        total = cursor.fetchone()['total']
        
        # 查询列表
        cursor.execute(f'''
            SELECT * FROM video_record {where_clause}
            ORDER BY id DESC LIMIT ? OFFSET ?
        ''', params + [page_size, offset])
        
        records = [dict(row) for row in cursor.fetchall()]
    
    return success({
        'list': records,
        'total': total,
        'page': page,
        'page_size': page_size
    })


@video_bp.route('/records/<int:record_id>', methods=['GET'])
@login_required
def get_video_record(record_id):
    """获取视频分析记录详情"""
    user_id = request.current_user['user_id']
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM video_record
            WHERE id = ? AND user_id = ?
        ''', (record_id, user_id))
        
        record = cursor.fetchone()
        
        if not record:
            return error("记录不存在或无权访问", code=404)
        
        record_dict = dict(record)
    
    return success(record_dict)
