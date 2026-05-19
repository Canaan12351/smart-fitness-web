# 基于「YOLO姿态识别 + AI大模型分析」的智能健身辅助系统

## 项目概述

本项目是一个基于人工智能技术的智能健身辅助系统，旨在通过先进的计算机视觉技术和深度学习模型，为健身爱好者提供智能化的动作识别、计数和分析服务。系统集成了图片分析、视频分析、实时摄像头检测、健身计划管理、饮食管理等多项功能，构建了一个完整的AI智能健身服务平台。

### 核心创新点

1. **多种健身动作识别**: 支持俯卧撑、深蹲、引体向上、仰卧起坐、哑铃弯举、肩部推举、哑铃飞鸟等7种常见健身动作的智能识别
2. **多模态检测方式**: 支持图片分析、视频分析、实时摄像头检测三种模式
3. **YOLO姿态估计**: 基于YOLO11姿态估计模型进行人体关键点检测
4. **智能动作计数**: 通过骨骼关键点角度变化自动统计动作次数
5. **AI动作分析**: 集成Qwen-VL-Plus多模态大模型，对健身动作的规范性进行智能分析并给出改进建议
6. **健身计划管理**: 支持健身计划创建、饮食计划、锻炼计划、体重记录等全方位管理
7. **食物识别分析**: 通过上传照片识别食物并分析营养成分，辅助饮食管理
8. **分层权限管理**: 支持管理员和普通用户的差异化功能访问

### 应用场景

- **个人健身**: 居家健身的动作指导和效果追踪
- **健身房**: 辅助教练进行动作规范性评估
- **康复训练**: 运动康复过程中的动作监测
- **健身教育**: 健身动作教学和培训
- **动作测试**: 标准化动作测试和评估

## 技术架构

### 整体架构设计

系统采用前后端分离架构设计，分为前端展示层、后端+算法服务层两个主要部分：

```
┌─────────────────┐    ┌─────────────────┐
│   前端层 (Vue3)  │────│  后端层 (Flask)  │
│   Port: 3000    │    │   Port: 5040    │
│  健身管理UI      │    │  业务逻辑处理     │
│  动作分析展示     │    │  AI姿态识别      │
└─────────────────┘    └─────────────────┘
                                │
                       ┌─────────────────┐    ┌─────────────────┐
                       │  文件服务         │    │   数据库        │
                       │   Port: 5040    │    │   SQLite 3      │
                       │  图片视频存储     │    │  健身记录数据     │
                       └─────────────────┘    └─────────────────┘
```

### 技术栈详解

#### 前端技术栈 (web-vue)
- **核心框架**: Vue 3.5.13 (Composition API)
- **UI组件库**: Element Plus 2.9.4
- **状态管理**: Pinia 2.3.1
- **路由管理**: Vue Router 4.5.0
- **HTTP客户端**: Axios 1.7.9
- **图表可视化**: ECharts 5.6.0
- **视频播放**: flv.js 1.6.2
- **构建工具**: Vite 6.1.0 + TypeScript 5.7.2
- **样式预处理**: Sass 1.84.0

#### 后端+算法端技术栈 (web-flask)
- **核心框架**: Flask (Python)
- **数据库**: SQLite 3
- **身份认证**: JWT (PyJWT 2.10.1)
- **图像处理**: OpenCV + NumPy
- **深度学习**: Ultralytics (YOLO11姿态估计)
- **多模态AI**: 阿里云百炼 Qwen-VL-Plus API
- **视频处理**: OpenCV视频流处理
- **实时检测**: 电脑摄像头实时流处理
- **跨域支持**: Flask-CORS 6.0.1

## 项目目录结构

### 前端目录结构 (web-vue)

```
web-vue/
├── src/
│   ├── api/                    # API接口定义
│   │   ├── fitness.ts          # 健身计划相关API
│   │   ├── video.ts            # 视频分析相关API
│   │   ├── image.ts            # 图片分析相关API
│   │   ├── camera.ts           # 实时检测相关API
│   │   ├── user.ts             # 用户相关API
│   │   ├── file_request.ts     # 文件上传API
│   │   └── request.ts          # 请求封装
│   ├── components/             # 公共组件
│   │   ├── Layout.vue          # 布局组件
│   │   ├── PoseVisualization.vue # 姿态可视化组件
│   │   └── Pagination/         # 分页组件
│   ├── views/                  # 页面组件
│   │   ├── admin/              # 管理员页面
│   │   │   ├── Dashboard.vue   # 管理控制台
│   │   │   ├── UserManagement.vue # 用户管理
│   │   │   └── PlanManagement.vue # 健身计划管理
│   │   ├── user/               # 用户页面
│   │   │   ├── Login.vue       # 登录页面
│   │   │   ├── Register.vue    # 注册页面
│   │   │   └── Profile.vue     # 个人中心
│   │   ├── fitness/            # 健身功能页面
│   │   │   ├── FitnessPlans.vue # 健身计划管理
│   │   │   ├── DietPlans.vue   # 饮食计划管理
│   │   │   ├── ExercisePlans.vue # 锻炼计划管理
│   │   │   ├── FoodAnalysis.vue # 食物识别分析
│   │   │   ├── ImageUpload.vue # 图片动作分析上传
│   │   │   ├── ImageRecords.vue # 图片分析记录
│   │   │   ├── VideoUpload.vue # 视频动作分析上传
│   │   │   ├── VideoRecords.vue # 视频分析记录
│   │   │   ├── CameraLive.vue  # 实时摄像头检测
│   │   │   └── CameraRecords.vue # 摄像头检测记录
│   │   └── Dashboard.vue       # 用户首页
│   ├── stores/                 # 状态管理
│   │   └── user.ts             # 用户状态管理
│   ├── types/                  # TypeScript类型定义
│   ├── utils/                  # 工具函数
│   └── router/                 # 路由配置
├── package.json                # 项目依赖配置
└── vite.config.ts              # Vite构建配置
```

### 后端目录结构 (web-flask)

```
web-flask/
├── algo/                       # 算法模块
│   ├── llm/                    # 大语言模型模块
│   │   ├── config.py           # LLM配置
│   │   ├── pose_llm_client.py  # 姿态分析LLM客户端
│   │   └── diet_llm_client.py  # 饮食分析LLM客户端
│   └── pose/                   # 姿态识别模块
│       ├── action_config.py    # 动作配置（7种健身动作）
│       └── pose_detector.py    # 姿态检测器
├── routes/                     # 路由模块
│   ├── health.py               # 健康检查路由
│   ├── user.py                 # 用户管理路由
│   ├── fitness.py              # 健身计划路由
│   ├── image.py                # 图片动作分析路由
│   ├── video.py                # 视频动作分析路由
│   ├── camera.py               # 实时动作检测路由
│   └── file.py                 # 文件管理路由
├── services/                   # 业务逻辑层
│   ├── fitness_service.py      # 健身计划服务
│   ├── image_service.py        # 图片分析服务
│   ├── video_service.py        # 视频分析服务
│   └── camera_service.py       # 摄像头检测服务
├── utils/                      # 工具模块
│   ├── db.py                   # 数据库工具
│   ├── models.py               # 数据模型
│   ├── jwt_util.py             # JWT工具
│   ├── response.py             # 响应格式化工具
│   └── security_utils.py       # 安全工具
├── clients/                    # 外部服务客户端
│   └── file_client.py          # 文件服务客户端
├── weights/                    # 模型权重目录
│   └── yolo11n-pose.pt        # YOLO11姿态估计模型
├── file_store/                 # 文件存储目录
├── temp/                       # 临时文件目录
├── app.py                      # 主应用程序
├── config.py                   # 配置文件
├── requirements.txt            # Python依赖
└── yyxz_sqlite.db             # SQLite数据库文件
```

## 核心功能模块

### 1. 用户管理系统

#### 功能特性
- **双重角色机制**: 支持管理员(role=1)和普通用户(role=0)两种角色
- **JWT身份认证**: 基于JSON Web Token的无状态身份验证
- **用户信息管理**: 支持头像、真实姓名、联系方式、年龄、性别、身高等个人信息管理
- **状态管理**: 支持用户启用/禁用状态控制

#### 数据模型
- 用户表: 存储用户基本信息、角色、状态、身体数据（年龄、性别、身高）
- 权限验证: 基于JWT的身份认证机制
- 角色管理: 管理员(role=1)和普通用户(role=0)

### 2. 健身动作识别系统

#### 支持的动作类型
系统支持7种常见健身动作的智能识别：

1. **俯卧撑 (push_up)**: 通过手肘角度变化检测，范围90°-160°
2. **深蹲 (squat)**: 通过膝盖角度变化检测，范围90°-160°
3. **引体向上 (pull_up)**: 通过手肘角度变化检测，范围80°-150°
4. **仰卧起坐 (sit_up)**: 通过髋关节角度变化检测，范围70°-120°
5. **哑铃弯举 (bicep_curl)**: 通过手肘角度变化检测，范围85°-125°
6. **肩部推举 (shoulder_press)**: 通过手肘角度变化检测，范围80°-110°
7. **哑铃飞鸟 (dumbbell_fly)**: 通过肩部角度变化检测，范围40°-80°

#### 关键点检测
- **检测模型**: YOLO11姿态估计模型
- **关键点数量**: 17个人体关键点
- **关键点类别**: 头部(5个)、上肢(6个)、下肢(6个)
- **检测方式**: 基于骨骼关键点的角度计算和状态机判断

#### 核心实现

**图片动作分析流程伪代码**
```python
def image_analysis(image_file, action_type):
    # 1. 保存上传图像 → 文件存储系统
    save_image(image_file)

    # 2. 加载YOLO姿态估计模型
    pose_model = load_yolo_pose_model()

    # 3. 执行姿态检测 → 获取17个关键点坐标
    keypoints = pose_model.predict(image_file)

    # 4. 计算关键角度
    angle = calculate_joint_angle(keypoints, action_type)

    # 5. 判断动作状态 → 正确/错误
    pose_state = evaluate_pose(angle, action_type)

    # 6. 绘制骨架可视化
    annotated_image = draw_skeleton(image, keypoints)

    # 7. 可选：调用AI大模型进行动作分析
    llm_analysis = analyze_with_llm(image, keypoints, action_type)

    # 8. 保存结果并返回
    return save_and_return_results(annotated_image, pose_state, llm_analysis)
```

### 3. 多模态检测方式

#### 图片动作分析 (Image Analysis)
- **功能特性**: 上传健身动作图片进行姿态分析
- **支持格式**: JPG, PNG等图片格式
- **分析流程**: 图片上传 → 姿态检测 → 关键角度计算 → 动作状态判断 → AI分析建议

#### 视频动作分析 (Video Analysis)
- **功能特性**: 处理健身动作视频进行连续帧分析和计数
- **支持格式**: MP4等视频格式
- **处理流程**: 视频上传 → 帧提取 → 逐帧姿态检测 → 动作计数 → 结果合成
- **进度跟踪**: 实时显示处理进度和状态
- **帧间隔设置**: 支持设置帧间隔以控制处理速度

**视频分析流程伪代码**
```python
def video_analysis(video_file, action_type, frame_interval):
    # 1. 保存视频文件
    save_video(video_file)

    # 2. 加载YOLO姿态估计模型
    pose_model = load_yolo_pose_model()

    # 3. 初始化动作计数器
    counter = ActionCounter(action_type)

    # 4. 逐帧提取和检测
    for frame_idx, frame in enumerate(extract_frames(video_file)):
        if frame_idx % frame_interval != 0:
            continue

        # 姿态检测
        keypoints = pose_model.predict(frame)

        # 更新计数
        count, angle, state = counter.update(keypoints)

        # 绘制结果
        annotated_frame = draw_skeleton(frame, keypoints, count, angle)
        write_to_result_video(annotated_frame)

    # 5. 合成结果视频
    result_video = generate_result_video()

    # 6. 返回结果
    return save_and_return_results(result_video, total_count=counter.count)
```

#### 实时动作检测 (Realtime Detection)
- **功能特性**: 连接摄像头进行实时健身动作检测和计数
- **实时处理**: 持续的帧处理和动作识别
- **动作计数**: 自动统计动作完成次数
- **会话管理**: 检测会话的创建、管理和记录
- **截图保存**: 支持保存关键帧用于AI分析

**实时检测流程伪代码**
```python
def realtime_detection(camera_stream, action_type):
    # 1. 创建检测会话
    session = create_session(action_type)

    # 2. 加载YOLO姿态估计模型
    pose_model = load_yolo_pose_model()

    # 3. 初始化动作计数器
    counter = ActionCounter(action_type)

    # 4. 实时帧处理循环
    while session_active:
        frame = receive_frame_from_frontend()

        # 姿态检测
        keypoints = pose_model.predict(frame)

        # 更新计数
        count, angle, state = counter.update(keypoints)

        # 绘制骨架和信息
        annotated_frame = draw_skeleton_with_info(frame, keypoints, count, angle, state)

        # 返回结果给前端
        send_to_frontend(annotated_frame, count, angle, state)
```

### 4. 健身计划管理系统

#### 功能特性
- **健身计划创建**: 用户可创建个性化健身计划，设定健身目标、当前体重、目标体重
- **计划状态管理**: 支持未开始、进行中、已完成三种状态
- **自动日期设置**: 自动设置7天计划周期
- **计划列表分页**: 支持分页查询健身计划列表
- **管理员功能**: 管理员可查看和管理所有用户的健身计划

#### 数据模型
- **FitnessPlan**: 健身计划主表，包含计划名称、健身目标、体重信息、起止日期等
- **DietPlan**: 饮食计划表，关联健身计划
- **ExercisePlan**: 锻炼计划表，关联健身计划
- **WeightRecord**: 体重记录表，追踪体重变化

### 5. 饮食管理系统

#### 功能特性
- **饮食计划生成**: 使用AI大模型生成个性化饮食计划
- **食物识别分析**: 通过上传照片识别食物并分析营养成分
- **营养成分分析**: 自动计算卡路里、蛋白质、碳水化合物、脂肪含量
- **饮食建议**: 基于健身目标给出饮食推荐

#### 核心实现

**食物识别分析流程伪代码**
```python
def food_analysis(image_file, fitness_plan_id):
    # 1. 保存食物图片
    save_image(image_file)

    # 2. 调用Qwen-VL大模型识别食物
    llm_response = call_qwen_vl_api(
        image=image_file,
        prompt="识别图片中的食物，分析其营养成分"
    )

    # 3. 解析营养成分
    nutrition_data = parse_nutrition(llm_response)

    # 4. 评估是否推荐
    is_recommended = evaluate_food(nutrition_data, fitness_plan_id)

    # 5. 保存分析结果
    return save_food_analysis(nutrition_data, is_recommended)
```

### 6. 体重记录系统

#### 功能特性
- **自动体重记录**: 创建健身计划时自动记录初始体重
- **体重追踪**: 支持定期记录体重变化
- **趋势分析**: 通过图表展示体重变化趋势
- **关联健身计划**: 体重记录与健身计划关联

#### 数据结构
```python
class WeightRecord:
    id: int                    # 记录ID
    user_id: int              # 用户ID
    fitness_plan_id: int      # 关联的健身计划ID
    weight: float             # 体重（kg）
    record_date: str          # 记录日期
    note: str                 # 备注
    create_time: str          # 创建时间
```

### 7. AI动作分析系统

#### 功能特性
- **Qwen-VL集成**: 集成阿里云百炼Qwen-VL-Plus多模态大模型
- **智能动作分析**: 结合姿态检测结果和原始图片进行深度分析
- **改进建议**: 基于AI分析给出动作改进建议
- **规范性判断**: 判断动作是否标准，指出问题所在

#### 核心实现

**AI动作分析流程伪代码**
```python
def ai_pose_analysis(image_path, keypoints, action_type, angle):
    # 1. 图像编码
    image_base64 = encode_image(image_path)

    # 2. 构建分析提示词
    prompt = f"""
    分析这张{action_type}动作图片：
    - 当前关键角度：{angle}度
    - 关键身体部位：{get_required_body_parts(action_type)}
    请判断动作是否标准，并给出改进建议。
    """

    # 3. 调用Qwen-VL Vision API
    llm_response = call_qwen_vl_api(
        image=image_base64,
        prompt=prompt
    )

    # 4. 解析分析结果
    analysis_result = parse_llm_response(llm_response)

    # 5. 判断是否标准
    is_standard = evaluate_standard(analysis_result)

    return {
        'analysis': analysis_result,
        'isStandard': is_standard,
        'suggestions': extract_suggestions(analysis_result)
    }
```

### 8. 检测记录管理

#### 记录类型
- **图片分析记录**: 存储图片动作分析的历史记录
- **视频分析记录**: 存储视频动作分析和计数记录
- **实时检测记录**: 存储实时摄像头检测的会话记录
- **截图快照记录**: 存储实时检测中保存的截图及AI分析

#### 记录内容
- **基础信息**: 检测时间、动作类型、用户ID
- **结果数据**: 动作计数、关键角度、动作状态
- **文件存储**: 原始图片/视频和结果图片/视频
- **AI分析**: AI大模型的分析结果和改进建议
