"""
姿态检测器模块 - 基于YOLO11的姿态估计和动作计数
"""
import cv2
import numpy as np
from ultralytics import YOLO
from config import YOLO_MODEL_PATH
from algo.pose.action_config import get_action_config, get_action_name
import os


class PoseDetector:
    """姿态检测器"""
    
    def __init__(self):
        """初始化姿态检测器"""
        if not os.path.exists(YOLO_MODEL_PATH):
            print(f"警告: YOLO模型文件不存在: {YOLO_MODEL_PATH}")
            print("请下载 yolo11n-pose.pt 模型文件并放置到 weights 目录")
            self.model = None
        else:
            self.model = YOLO(YOLO_MODEL_PATH)
        self.action_type = None
        self.action_config = None
        
    def set_action_type(self, action_type):
        """设置动作类型"""
        self.action_type = action_type
        self.action_config = get_action_config(action_type)
        
    def calculate_angle(self, point1, point2, point3):
        """
        计算三个点形成的角度
        
        参数:
            point1: 第一个点 (x, y)
            point2: 顶点 (x, y)
            point3: 第三个点 (x, y)
        
        返回:
            角度值（度）
        """
        # 计算向量
        vector1 = np.array([point1[0] - point2[0], point1[1] - point2[1]])
        vector2 = np.array([point3[0] - point2[0], point3[1] - point2[1]])
        
        # 计算向量的模
        len_vector1 = np.linalg.norm(vector1)
        len_vector2 = np.linalg.norm(vector2)
        
        if len_vector1 == 0 or len_vector2 == 0:
            return 0
        
        # 计算夹角余弦值
        cos_angle = np.dot(vector1, vector2) / (len_vector1 * len_vector2)
        
        # 限制余弦值范围
        cos_angle = np.clip(cos_angle, -1.0, 1.0)
        
        # 计算角度（弧度转度）
        angle = np.arccos(cos_angle) * 180 / np.pi
        
        return angle
    
    def extract_keypoints(self, results):
        """
        从YOLO结果中提取关键点
        
        返回:
            keypoints: numpy数组，形状为 (17, 3)，每个关键点包含 [x, y, confidence]
        """
        if len(results) == 0 or results[0].keypoints is None:
            return None
        
        # 获取第一个检测到的人的关键点
        keypoints = results[0].keypoints.data[0].cpu().numpy()
        
        return keypoints
    
    def get_angle_from_keypoints(self, keypoints):
        """
        根据关键点计算动作角度
        
        参数:
            keypoints: 关键点数组
        
        返回:
            angle: 计算得到的角度
        """
        if keypoints is None or self.action_config is None:
            return 0
        
        # 获取配置的关键点索引
        kp_indices = self.action_config['keypoints']
        alt_kp_indices = self.action_config.get('alt_keypoints', [])
        
        # 提取关键点坐标
        points = []
        for idx in kp_indices:
            if idx < len(keypoints):
                x, y, conf = keypoints[idx]
                if conf > 0.5:  # 置信度阈值
                    points.append((x, y))
                else:
                    points.append(None)
            else:
                points.append(None)
        
        # 检查是否所有关键点都有效
        if None in points:
            # 尝试使用备用关键点
            points = []
            for idx in alt_kp_indices:
                if idx < len(keypoints):
                    x, y, conf = keypoints[idx]
                    if conf > 0.5:
                        points.append((x, y))
                    else:
                        points.append(None)
                else:
                    points.append(None)
        
        if None in points or len(points) < 3:
            return 0
        
        # 计算角度
        angle = self.calculate_angle(points[0], points[1], points[2])
        
        return angle
    
    def detect_pose(self, image):
        """
        检测图片中的姿态
        
        参数:
            image: 输入图像（numpy数组或图像路径）
        
        返回:
            dict: {
                'keypoints': 关键点数组,
                'angle': 关键角度,
                'annotated_image': 标注后的图像,
                'detected': 是否检测到人体
            }
        """
        if self.model is None:
            return {
                'keypoints': None,
                'angle': 0,
                'annotated_image': image if isinstance(image, np.ndarray) else cv2.imread(image),
                'detected': False,
                'error': 'YOLO模型未加载'
            }
        
        # 执行推理
        results = self.model(image, verbose=False)
        
        # 提取关键点
        keypoints = self.extract_keypoints(results)
        
        if keypoints is None:
            return {
                'keypoints': None,
                'angle': 0,
                'annotated_image': image if isinstance(image, np.ndarray) else cv2.imread(image),
                'detected': False
            }
        
        # 计算角度
        angle = self.get_angle_from_keypoints(keypoints)
        
        # 绘制骨架和关键点
        annotated_image = results[0].plot()
        
        return {
            'keypoints': keypoints,
            'angle': angle,
            'annotated_image': annotated_image,
            'detected': True
        }
    
    def draw_info(self, image, angle, count=None, state=None):
        """
        在图像上绘制信息
        
        参数:
            image: 输入图像
            angle: 角度值
            count: 计数值
            state: 动作状态
        
        返回:
            绘制信息后的图像
        """
        img = image.copy()
        
        # 绘制动作名称
        action_name = get_action_name(self.action_type)
        cv2.putText(img, f"Action: {action_name}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        # 绘制角度
        cv2.putText(img, f"Angle: {int(angle)}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
        
        # 绘制计数
        if count is not None:
            cv2.putText(img, f"Count: {count}", (10, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        
        # 绘制状态
        if state is not None:
            cv2.putText(img, f"State: {state}", (10, 120),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        
        return img


class ActionCounter:
    """动作计数器"""
    
    def __init__(self, action_type):
        """初始化计数器"""
        self.action_type = action_type
        self.config = get_action_config(action_type)
        self.count = 0
        self.state = "up"  # up or down
        
    def update(self, angle):
        """
        更新计数器
        
        参数:
            angle: 当前角度
        
        返回:
            (count, state): 当前计数和状态
        """
        if self.config is None:
            return self.count, self.state
        
        down_threshold = self.config['down_threshold']
        up_threshold = self.config['up_threshold']
        
        # 状态机判断
        if angle < down_threshold and self.state == "up":
            self.state = "down"
        elif angle > up_threshold and self.state == "down":
            self.state = "up"
            self.count += 1
        
        return self.count, self.state
    
    def reset(self):
        """重置计数器"""
        self.count = 0
        self.state = "up"
