"""
数据库工具模块
"""
import sqlite3
import threading
from contextlib import contextmanager
from config import DATABASE_PATH

# 线程局部存储
_thread_local = threading.local()


def get_connection():
    """获取数据库连接"""
    if not hasattr(_thread_local, 'connection'):
        _thread_local.connection = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        _thread_local.connection.row_factory = sqlite3.Row
    return _thread_local.connection


@contextmanager
def get_db():
    """
    数据库上下文管理器
    使用示例:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(...)
    """
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e


def init_database():
    """初始化数据库，创建所有表"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 创建用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(100) NOT NULL,
                real_name VARCHAR(50),
                phone VARCHAR(20),
                email VARCHAR(100),
                avatar_bucket VARCHAR(50),
                avatar_object_key VARCHAR(255),
                role INTEGER NOT NULL DEFAULT 0,
                status INTEGER NOT NULL DEFAULT 1,
                age INTEGER,
                gender INTEGER,
                height REAL,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                update_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
        ''')
        
        # 创建健身计划表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fitness_plan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                plan_name VARCHAR(100) NOT NULL,
                fitness_goal VARCHAR(50) NOT NULL,
                current_weight REAL,
                target_weight REAL,
                start_date DATE,
                end_date DATE,
                status INTEGER NOT NULL DEFAULT 0,
                description TEXT,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                update_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES user(id)
            )
        ''')
        
        # 创建饮食计划表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS diet_plan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fitness_plan_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                plan_content TEXT,
                daily_calories INTEGER,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                update_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (fitness_plan_id) REFERENCES fitness_plan(id),
                FOREIGN KEY (user_id) REFERENCES user(id)
            )
        ''')
        
        # 创建锻炼计划表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS exercise_plan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fitness_plan_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                plan_content TEXT,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                update_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (fitness_plan_id) REFERENCES fitness_plan(id),
                FOREIGN KEY (user_id) REFERENCES user(id)
            )
        ''')
        
        # 创建体重记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weight_record (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                fitness_plan_id INTEGER,
                weight REAL NOT NULL,
                record_date DATE NOT NULL,
                note TEXT,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES user(id),
                FOREIGN KEY (fitness_plan_id) REFERENCES fitness_plan(id)
            )
        ''')
        
        # 创建食物分析表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS food_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                fitness_plan_id INTEGER,
                image_bucket VARCHAR(50),
                image_object_key VARCHAR(255),
                food_name VARCHAR(100),
                calories REAL,
                protein REAL,
                carbs REAL,
                fat REAL,
                analysis_result TEXT,
                is_recommended INTEGER,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES user(id),
                FOREIGN KEY (fitness_plan_id) REFERENCES fitness_plan(id)
            )
        ''')
        
        # 创建图片分析记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS image_record (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action_type VARCHAR(50) NOT NULL,
                original_bucket VARCHAR(50),
                original_object_key VARCHAR(255),
                result_bucket VARCHAR(50),
                result_object_key VARCHAR(255),
                pose_state VARCHAR(50),
                pose_angle REAL,
                pose_message TEXT,
                status INTEGER NOT NULL DEFAULT 0,
                progress INTEGER DEFAULT 0,
                is_standard INTEGER,
                llm_analysis_result TEXT,
                error_message TEXT,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                update_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES user(id)
            )
        ''')
        
        # 创建视频分析记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS video_record (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action_type VARCHAR(50) NOT NULL,
                original_bucket VARCHAR(50),
                original_object_key VARCHAR(255),
                result_bucket VARCHAR(50),
                result_object_key VARCHAR(255),
                action_count INTEGER DEFAULT 0,
                status INTEGER NOT NULL DEFAULT 0,
                progress INTEGER DEFAULT 0,
                frame_interval INTEGER DEFAULT 1,
                total_frames INTEGER DEFAULT 0,
                processed_frames INTEGER DEFAULT 0,
                error_message TEXT,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                update_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES user(id)
            )
        ''')
        
        # 创建动作分析表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS action_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_record_id INTEGER NOT NULL,
                action_sequence TEXT,
                is_standard INTEGER,
                llm_analysis_result TEXT,
                frame_image_bucket VARCHAR(50),
                frame_image_object_key VARCHAR(255),
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (video_record_id) REFERENCES video_record(id)
            )
        ''')
        
        # 创建摄像头会话记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS camera_session_record (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id VARCHAR(50) NOT NULL UNIQUE,
                user_id INTEGER NOT NULL,
                action_type VARCHAR(50) NOT NULL,
                total_count INTEGER DEFAULT 0,
                snapshot_count INTEGER DEFAULT 0,
                status INTEGER DEFAULT 1,
                start_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                end_time TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user(id)
            )
        ''')
        
        # 创建摄像头快照表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS camera_snapshot (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_record_id INTEGER NOT NULL,
                image_bucket VARCHAR(50),
                image_object_key VARCHAR(255),
                analysis_status INTEGER DEFAULT 0,
                is_standard INTEGER,
                analysis_result TEXT,
                create_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                update_time TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (session_record_id) REFERENCES camera_session_record(id)
            )
        ''')
        
        # 初始化默认管理员账号
        cursor.execute("SELECT COUNT(*) as count FROM user WHERE username = 'admin'")
        if cursor.fetchone()['count'] == 0:
            import hashlib
            admin_password = hashlib.md5('123456'.encode()).hexdigest()
            cursor.execute('''
                INSERT INTO user (username, password, real_name, role, status)
                VALUES ('admin', ?, '系统管理员', 1, 1)
            ''', (admin_password,))
            
        # 初始化测试用户
        cursor.execute("SELECT COUNT(*) as count FROM user WHERE username = 'test'")
        if cursor.fetchone()['count'] == 0:
            import hashlib
            test_password = hashlib.md5('123456'.encode()).hexdigest()
            cursor.execute('''
                INSERT INTO user (username, password, real_name, role, status)
                VALUES ('test', ?, '测试用户', 0, 1)
            ''', (test_password,))
        
        conn.commit()
        print("数据库初始化成功!")


def dict_from_row(row):
    """将sqlite3.Row对象转换为字典"""
    if row is None:
        return None
    return dict(row)


def execute_query(query, params=None):
    """执行查询并返回结果"""
    with get_db() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor.fetchall()


def execute_one(query, params=None):
    """执行查询并返回单条结果"""
    with get_db() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor.fetchone()


def execute_insert(query, params=None):
    """执行插入并返回新记录ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor.lastrowid


def execute_update(query, params=None):
    """执行更新"""
    with get_db() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor.rowcount
