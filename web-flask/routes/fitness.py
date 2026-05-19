"""
健身计划路由
"""
from flask import Blueprint, request
from utils.db import get_db, dict_from_row
from utils.response import success, error, bad_request
from utils.jwt_util import login_required
from datetime import datetime, timedelta
from algo.llm.diet_llm_client import DietLLMClient

fitness_bp = Blueprint('fitness', __name__, url_prefix='/api/fitness')


@fitness_bp.route('/plans', methods=['GET'])
@login_required
def get_fitness_plans():
    """获取健身计划列表"""
    user_id = request.current_user['user_id']
    role = request.current_user['role']
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    
    offset = (page - 1) * page_size
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 管理员可以查看所有计划
        if role == 1:
            cursor.execute("SELECT COUNT(*) as total FROM fitness_plan")
            total = cursor.fetchone()['total']
            
            cursor.execute('''
                SELECT fp.*, u.username, u.real_name
                FROM fitness_plan fp
                LEFT JOIN user u ON fp.user_id = u.id
                ORDER BY fp.id DESC LIMIT ? OFFSET ?
            ''', (page_size, offset))
        else:
            cursor.execute("SELECT COUNT(*) as total FROM fitness_plan WHERE user_id = ?", (user_id,))
            total = cursor.fetchone()['total']
            
            cursor.execute('''
                SELECT * FROM fitness_plan
                WHERE user_id = ?
                ORDER BY id DESC LIMIT ? OFFSET ?
            ''', (user_id, page_size, offset))
        
        plans = [dict_from_row(row) for row in cursor.fetchall()]
    
    return success({
        'list': plans,
        'total': total,
        'page': page,
        'page_size': page_size
    })


@fitness_bp.route('/plans', methods=['POST'])
@login_required
def create_fitness_plan():
    """创建健身计划"""
    user_id = request.current_user['user_id']
    data = request.json
    
    plan_name = data.get('plan_name')
    fitness_goal = data.get('fitness_goal')
    current_weight = data.get('current_weight')
    target_weight = data.get('target_weight')
    description = data.get('description')
    
    if not plan_name or not fitness_goal:
        return bad_request("计划名称和健身目标不能为空")
    
    # 自动设置7天计划周期
    start_date = datetime.now().date()
    end_date = start_date + timedelta(days=7)
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 插入健身计划
        cursor.execute('''
            INSERT INTO fitness_plan (user_id, plan_name, fitness_goal, current_weight, target_weight, 
                                     start_date, end_date, status, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
        ''', (user_id, plan_name, fitness_goal, current_weight, target_weight, 
              start_date, end_date, description))
        
        plan_id = cursor.lastrowid
        
        # 如果提供了当前体重，自动创建初始体重记录
        if current_weight:
            cursor.execute('''
                INSERT INTO weight_record (user_id, fitness_plan_id, weight, record_date)
                VALUES (?, ?, ?, ?)
            ''', (user_id, plan_id, current_weight, start_date))
    
    return success({'plan_id': plan_id}, "健身计划创建成功")


@fitness_bp.route('/plans/<int:plan_id>', methods=['GET'])
@login_required
def get_fitness_plan(plan_id):
    """获取健身计划详情"""
    user_id = request.current_user['user_id']
    role = request.current_user['role']
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        if role == 1:
            cursor.execute("SELECT * FROM fitness_plan WHERE id = ?", (plan_id,))
        else:
            cursor.execute("SELECT * FROM fitness_plan WHERE id = ? AND user_id = ?", (plan_id, user_id))
        
        plan = cursor.fetchone()
        
        if not plan:
            return error("计划不存在或无权访问", code=404)
        
        plan_dict = dict_from_row(plan)
        
        # 获取饮食计划
        cursor.execute("SELECT * FROM diet_plan WHERE fitness_plan_id = ?", (plan_id,))
        diet_plan = cursor.fetchone()
        plan_dict['diet_plan'] = dict_from_row(diet_plan) if diet_plan else None
        
        # 获取锻炼计划
        cursor.execute("SELECT * FROM exercise_plan WHERE fitness_plan_id = ?", (plan_id,))
        exercise_plan = cursor.fetchone()
        plan_dict['exercise_plan'] = dict_from_row(exercise_plan) if exercise_plan else None
        
        # 获取体重记录
        cursor.execute('''
            SELECT * FROM weight_record
            WHERE fitness_plan_id = ?
            ORDER BY record_date DESC
        ''', (plan_id,))
        weight_records = [dict_from_row(row) for row in cursor.fetchall()]
        plan_dict['weight_records'] = weight_records
    
    return success(plan_dict)


@fitness_bp.route('/diet-plans', methods=['POST'])
@login_required
def create_diet_plan():
    """创建饮食计划（使用AI生成）"""
    user_id = request.current_user['user_id']
    data = request.json
    
    fitness_plan_id = data.get('fitness_plan_id')
    
    if not fitness_plan_id:
        return bad_request("健身计划ID不能为空")
    
    # 验证健身计划是否存在且属于当前用户
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT fp.*, u.age, u.gender
            FROM fitness_plan fp
            LEFT JOIN user u ON fp.user_id = u.id
            WHERE fp.id = ? AND fp.user_id = ?
        ''', (fitness_plan_id, user_id))
        
        plan = cursor.fetchone()
        
        if not plan:
            return error("健身计划不存在或无权访问", code=404)
        
        plan_dict = dict_from_row(plan)
        
        # 使用AI生成饮食计划
        llm_client = DietLLMClient()
        result = llm_client.generate_diet_plan(
            fitness_goal=plan_dict['fitness_goal'],
            current_weight=plan_dict['current_weight'],
            target_weight=plan_dict['target_weight'],
            age=plan_dict.get('age'),
            gender=plan_dict.get('gender')
        )
        
        # 保存饮食计划
        cursor.execute('''
            INSERT INTO diet_plan (fitness_plan_id, user_id, plan_content, daily_calories)
            VALUES (?, ?, ?, ?)
        ''', (fitness_plan_id, user_id, result['plan_content'], result['daily_calories']))
        
        diet_plan_id = cursor.lastrowid
    
    return success({
        'diet_plan_id': diet_plan_id,
        'plan_content': result['plan_content'],
        'daily_calories': result['daily_calories']
    }, "饮食计划生成成功")


@fitness_bp.route('/weight-records', methods=['POST'])
@login_required
def create_weight_record():
    """创建体重记录"""
    user_id = request.current_user['user_id']
    data = request.json
    
    fitness_plan_id = data.get('fitness_plan_id')
    weight = data.get('weight')
    record_date = data.get('record_date', datetime.now().date())
    note = data.get('note')
    
    if not weight:
        return bad_request("体重不能为空")
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO weight_record (user_id, fitness_plan_id, weight, record_date, note)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, fitness_plan_id, weight, record_date, note))
        
        record_id = cursor.lastrowid
    
    return success({'record_id': record_id}, "体重记录添加成功")


@fitness_bp.route('/food-analysis', methods=['POST'])
@login_required
def analyze_food():
    """分析食物（需要配合文件上传）"""
    # 此路由需要配合文件上传，将在file.py中实现
    return success(message="请使用文件上传接口进行食物分析")
