# 智能健身辅助系统 - 数据库导出文件

## 文件说明

本目录包含智能健身辅助系统的数据库导出SQL脚本文件。

## 文件列表

- `smart_fitness_database_20251222_085547.sql` - 完整的数据库结构和数据导出文件

## 数据库结构

系统包含以下12个数据表：

### 核心用户表
- **user** - 用户信息表（包含管理员和普通用户）
- **fitness_plan** - 健身计划表
- **diet_plan** - 饮食计划表
- **exercise_plan** - 锻炼计划表
- **weight_record** - 体重记录表

### 健身分析表
- **image_record** - 图片动作分析记录表
- **video_record** - 视频动作分析记录表
- **action_analysis** - 动作分析详情表
- **camera_session_record** - 摄像头检测会话记录表
- **camera_snapshot** - 摄像头快照分析表

### 食物分析表
- **food_analysis** - 食物营养成分分析表

### 系统表
- **sqlite_sequence** - SQLite自增序列表

## 默认用户账号

系统中预设了以下用户账号：

| 用户名 | 密码 | 角色 | 真实姓名 | 说明 |
|--------|------|------|----------|------|
| admin | 123456 | 管理员 | 系统管理员 | 拥有管理权限 |
| test | 123456 | 普通用户 | 测试用户 | 正常用户权限 |
| zhangsan | 123456 | 普通用户 | 刘克泽 | 正常用户权限 |

**注意**: 密码在数据库中使用MD5加密存储（e10adc3949ba59abbe56e057f20f883e）

## 使用方法

### 1. 恢复数据库
```bash
# 创建新的SQLite数据库
sqlite3 fitness_new.db

# 导入SQL脚本
sqlite3 fitness_new.db < smart_fitness_database_20251222_085547.sql
```

### 2. 在Python中使用
```python
import sqlite3

# 创建新数据库连接
conn = sqlite3.connect('fitness_new.db')

# 读取并执行SQL文件
with open('smart_fitness_database_20251222_085547.sql', 'r', encoding='utf-8') as f:
    sql_script = f.read()
    conn.executescript(sql_script)

conn.commit()
conn.close()
```

### 3. 数据库配置更新
将新数据库文件复制到 `web-flask/database/` 目录，并更新配置文件中的数据库路径。

## 数据导出时间

- **导出时间**: 2025-12-22 08:55:47
- **导出工具**: Python SQLite导出脚本
- **源数据库**: web-flask/database/fitness.db
- **数据库大小**: 80.00 KB
- **SQL文件大小**: 20.81 KB

## 注意事项

1. 本SQL文件包含完整的表结构和现有数据
2. 导入前请确保目标数据库为空
3. 密码已加密，无需重新处理
4. 外键关系已完整保留
5. 索引定义包含在脚本中

## 系统功能对应表

- 用户管理 → user表
- 健身计划 → fitness_plan, diet_plan, exercise_plan
- 动作分析 → image_record, video_record, action_analysis
- 实时检测 → camera_session_record, camera_snapshot
- 饮食分析 → food_analysis
- 体重记录 → weight_record

---

**智能健身辅助系统**  
基于YOLO姿态识别 + AI大模型分析  
版本: 1.0