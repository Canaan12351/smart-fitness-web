"""
动作配置模块 - 定义7种健身动作的检测参数
"""

# 动作类型枚举
ACTION_TYPES = {
    'push_up': '俯卧撑',
    'squat': '深蹲',
    'pull_up': '引体向上',
    'sit_up': '仰卧起坐',
    'bicep_curl': '哑铃弯举',
    'shoulder_press': '肩部推举',
    'dumbbell_fly': '哑铃飞鸟'
}

# 动作配置详情
ACTION_CONFIGS = {
    'push_up': {
        'name': '俯卧撑',
        'keypoints': [5, 7, 9],  # 左肩、左肘、左腕
        'alt_keypoints': [6, 8, 10],  # 右肩、右肘、右腕
        'angle_range': (90, 160),
        'down_threshold': 100,
        'up_threshold': 145,
        'description': '监测手肘弯曲角度'
    },
    'squat': {
        'name': '深蹲',
        'keypoints': [11, 13, 15],  # 左髋、左膝、左踝
        'alt_keypoints': [12, 14, 16],  # 右髋、右膝、右踝
        'angle_range': (90, 160),
        'down_threshold': 100,
        'up_threshold': 145,
        'description': '监测膝盖弯曲角度'
    },
    'pull_up': {
        'name': '引体向上',
        'keypoints': [5, 7, 9],  # 左肩、左肘、左腕
        'alt_keypoints': [6, 8, 10],  # 右肩、右肘、右腕
        'angle_range': (80, 150),
        'down_threshold': 95,
        'up_threshold': 140,
        'description': '监测手肘弯曲角度'
    },
    'sit_up': {
        'name': '仰卧起坐',
        'keypoints': [5, 11, 13],  # 左肩、左髋、左膝
        'alt_keypoints': [6, 12, 14],  # 右肩、右髋、右膝
        'angle_range': (70, 120),
        'down_threshold': 85,
        'up_threshold': 110,
        'description': '监测髋关节角度'
    },
    'bicep_curl': {
        'name': '哑铃弯举',
        'keypoints': [5, 7, 9],  # 左肩、左肘、左腕
        'alt_keypoints': [6, 8, 10],  # 右肩、右肘、右腕
        'angle_range': (85, 125),
        'down_threshold': 100,
        'up_threshold': 115,
        'description': '监测手肘弯曲角度'
    },
    'shoulder_press': {
        'name': '肩部推举',
        'keypoints': [5, 7, 9],  # 左肩、左肘、左腕
        'alt_keypoints': [6, 8, 10],  # 右肩、右肘、右腕
        'angle_range': (80, 110),
        'down_threshold': 90,
        'up_threshold': 105,
        'description': '监测手肘角度'
    },
    'dumbbell_fly': {
        'name': '哑铃飞鸟',
        'keypoints': [5, 6, 8],  # 左肩、右肩、右肘
        'alt_keypoints': [5, 6, 7],  # 左肩、右肩、左肘
        'angle_range': (40, 80),
        'down_threshold': 50,
        'up_threshold': 70,
        'description': '监测肩部角度'
    }
}

# YOLO17个关键点定义
KEYPOINT_NAMES = [
    'nose',           # 0: 鼻子
    'left_eye',       # 1: 左眼
    'right_eye',      # 2: 右眼
    'left_ear',       # 3: 左耳
    'right_ear',      # 4: 右耳
    'left_shoulder',  # 5: 左肩
    'right_shoulder', # 6: 右肩
    'left_elbow',     # 7: 左肘
    'right_elbow',    # 8: 右肘
    'left_wrist',     # 9: 左腕
    'right_wrist',    # 10: 右腕
    'left_hip',       # 11: 左髋
    'right_hip',      # 12: 右髋
    'left_knee',      # 13: 左膝
    'right_knee',     # 14: 右膝
    'left_ankle',     # 15: 左踝
    'right_ankle'     # 16: 右踝
]


def get_action_config(action_type):
    """获取动作配置"""
    return ACTION_CONFIGS.get(action_type)


def get_action_name(action_type):
    """获取动作名称"""
    return ACTION_TYPES.get(action_type, '未知动作')


def is_valid_action_type(action_type):
    """验证动作类型是否有效"""
    return action_type in ACTION_TYPES
