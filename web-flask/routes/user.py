"""
用户管理路由
"""
from flask import Blueprint, request
from utils.db import get_db, dict_from_row
from utils.response import success, error, bad_request
from utils.jwt_util import generate_token, login_required, admin_required
from utils.security_utils import md5_encrypt, validate_username, validate_password, validate_email, validate_phone

user_bp = Blueprint('user', __name__, url_prefix='/api/user')


@user_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return bad_request("用户名和密码不能为空")
    
    # 加密密码
    encrypted_password = md5_encrypt(password)
    
    # 查询用户
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM user WHERE username = ? AND password = ?",
            (username, encrypted_password)
        )
        user = cursor.fetchone()
    
    if not user:
        return error("用户名或密码错误", code=401)
    
    user_dict = dict_from_row(user)
    
    # 检查用户状态
    if user_dict['status'] == 0:
        return error("账号已被禁用", code=403)
    
    # 生成Token
    token = generate_token(user_dict['id'], user_dict['username'], user_dict['role'])
    
    return success({
        'token': token,
        'user': {
            'id': user_dict['id'],
            'username': user_dict['username'],
            'real_name': user_dict['real_name'],
            'role': user_dict['role'],
            'avatar_bucket': user_dict['avatar_bucket'],
            'avatar_object_key': user_dict['avatar_object_key']
        }
    }, "登录成功")


@user_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.json
    username = data.get('username')
    password = data.get('password')
    real_name = data.get('real_name')
    phone = data.get('phone')
    email = data.get('email')
    
    # 验证用户名
    valid, msg = validate_username(username)
    if not valid:
        return bad_request(msg)
    
    # 验证密码
    valid, msg = validate_password(password)
    if not valid:
        return bad_request(msg)
    
    # 验证邮箱
    if email:
        valid, msg = validate_email(email)
        if not valid:
            return bad_request(msg)
    
    # 验证手机号
    if phone:
        valid, msg = validate_phone(phone)
        if not valid:
            return bad_request(msg)
    
    # 检查用户名是否已存在
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM user WHERE username = ?", (username,))
        if cursor.fetchone()['count'] > 0:
            return error("用户名已存在", code=400)
        
        # 加密密码
        encrypted_password = md5_encrypt(password)
        
        # 插入用户
        cursor.execute('''
            INSERT INTO user (username, password, real_name, phone, email, role, status)
            VALUES (?, ?, ?, ?, ?, 0, 1)
        ''', (username, encrypted_password, real_name, phone, email))
        
        user_id = cursor.lastrowid
    
    return success({'user_id': user_id}, "注册成功")


@user_bp.route('/info', methods=['GET'])
@login_required
def get_user_info():
    """获取用户信息"""
    user_id = request.current_user['user_id']
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user WHERE id = ?", (user_id,))
        user = cursor.fetchone()
    
    if not user:
        return error("用户不存在", code=404)
    
    user_dict = dict_from_row(user)
    
    # 移除敏感信息
    user_dict.pop('password', None)
    
    return success(user_dict)


@user_bp.route('/update', methods=['PUT'])
@login_required
def update_user_info():
    """更新用户信息"""
    user_id = request.current_user['user_id']
    data = request.json
    
    # 允许更新的字段
    allowed_fields = ['real_name', 'phone', 'email', 'age', 'gender', 'height', 'avatar_bucket', 'avatar_object_key']
    
    # 构建更新SQL
    update_fields = []
    update_values = []
    
    for field in allowed_fields:
        if field in data:
            update_fields.append(f"{field} = ?")
            update_values.append(data[field])
    
    if not update_fields:
        return bad_request("没有需要更新的字段")
    
    update_values.append(user_id)
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            f"UPDATE user SET {', '.join(update_fields)}, update_time = datetime('now', 'localtime') WHERE id = ?",
            update_values
        )
    
    return success(message="更新成功")


@user_bp.route('/change-password', methods=['PUT'])
@login_required
def change_password():
    """修改密码"""
    user_id = request.current_user['user_id']
    data = request.json
    
    old_password = data.get('old_password')
    new_password = data.get('new_password')
    
    if not old_password or not new_password:
        return bad_request("旧密码和新密码不能为空")
    
    # 验证新密码格式
    valid, msg = validate_password(new_password)
    if not valid:
        return bad_request(msg)
    
    # 验证旧密码
    old_encrypted = md5_encrypt(old_password)
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT password FROM user WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        
        if not user or user['password'] != old_encrypted:
            return error("旧密码不正确", code=400)
        
        # 更新密码
        new_encrypted = md5_encrypt(new_password)
        cursor.execute(
            "UPDATE user SET password = ?, update_time = datetime('now', 'localtime') WHERE id = ?",
            (new_encrypted, user_id)
        )
    
    return success(message="密码修改成功")


@user_bp.route('/list', methods=['GET'])
@admin_required
def get_user_list():
    """获取用户列表（管理员）"""
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    
    offset = (page - 1) * page_size
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 构建查询条件
        where_clause = ""
        params = []
        
        if keyword:
            where_clause = "WHERE username LIKE ? OR real_name LIKE ?"
            params = [f'%{keyword}%', f'%{keyword}%']
        
        # 查询总数
        cursor.execute(f"SELECT COUNT(*) as total FROM user {where_clause}", params)
        total = cursor.fetchone()['total']
        
        # 查询列表
        cursor.execute(
            f"SELECT id, username, real_name, phone, email, role, status, age, gender, height, create_time FROM user {where_clause} ORDER BY id DESC LIMIT ? OFFSET ?",
            params + [page_size, offset]
        )
        users = [dict_from_row(row) for row in cursor.fetchall()]
    
    return success({
        'list': users,
        'total': total,
        'page': page,
        'page_size': page_size
    })


@user_bp.route('/update-status', methods=['PUT'])
@admin_required
def update_user_status():
    """更新用户状态（管理员）"""
    data = request.json
    user_id = data.get('user_id')
    status = data.get('status')
    
    if user_id is None or status is None:
        return bad_request("用户ID和状态不能为空")
    
    if status not in [0, 1]:
        return bad_request("状态值无效")
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE user SET status = ?, update_time = datetime('now', 'localtime') WHERE id = ?",
            (status, user_id)
        )
    
    return success(message="状态更新成功")
