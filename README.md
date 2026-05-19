# 智能健身辅助系统

基于YOLO11姿态识别和Qwen-VL-Plus AI大模型的智能健身辅助系统，支持图片分析、视频分析、实时检测、健身计划管理等功能。

## 项目概述

本系统是一个完整的AI智能健身辅助平台，通过计算机视觉和深度学习技术，为用户提供：

- 🎯 **7种健身动作识别**：俯卧撑、深蹲、引体向上、仰卧起坐、哑铃弯举、肩部推举、哑铃飞鸟
- 📸 **图片动作分析**：上传图片进行姿态识别和AI评估
- 🎥 **视频动作分析**：自动计数和动作规范性检测
- 📹 **实时检测**：使用摄像头进行实时动作监测和计数
- 📅 **健身计划管理**：创建和管理个性化健身计划
- 🍎 **饮食管理**：AI生成饮食计划和食物营养分析

## 技术架构

### 后端 (web-flask)

- **框架**：Flask 3.0
- **数据库**：SQLite 3
- **AI模型**：
  - YOLO11姿态估计（Ultralytics 8.3）
  - 阿里云百炼Qwen-VL-Plus多模态大模型
- **图像处理**：OpenCV 4.10
- **身份认证**：JWT (PyJWT 2.10)

### 前端 (web-vue)

- **框架**：Vue 3.5 + TypeScript 5.7
- **UI库**：Element Plus 2.9
- **状态管理**：Pinia 2.3
- **路由**：Vue Router 4.5
- **构建工具**：Vite 6.1

## 快速开始

### 一键启动（推荐）

**Windows用户**：双击根目录下的 `快速启动.bat` 文件即可自动启动前后端服务！

服务启动后会自动打开浏览器访问系统。

### 环境要求

### 环境要求

- Python 3.8+
- Node.js 16+
- 摄像头（用于实时检测功能）

### 手动启动

#### 1. 后端启动

#### 方式一：快速启动（推荐）
```bash
cd web-flask
# Windows用户：双击 start.bat
# 或命令行运行：start.bat
```

#### 方式二：Python启动
```bash
cd web-flask

# 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 配置环境变量（.env文件）
DASHSCOPE_API_KEY=sk-4824e03fb8a143aea0712a67777a3186

# 启动服务
python start_server.py
```

#### ✅ 配置状态验证
运行配置验证脚本：
```bash
python test_config.py
```

**当前后端配置状态**：
- ✅ Python依赖已安装 (9个包)
- ✅ YOLO模型已下载 (5.97 MB)
- ✅ API密钥已配置
- ✅ 数据库已初始化 (72 KB, 2个默认用户)
- ✅ 配置验证：15/15 项通过

后端服务将在 `http://localhost:5041` 启动。

#### 2. 前端启动

**方式一：使用启动脚本**
```bash
cd web-vue
# Windows用户：双击 start.bat
# 或命令行运行：start.bat
```

**方式二：命令行启动**
```bash
cd web-vue

# 安装依赖（首次运行）
npm install

# 启动开发服务器
npm run dev
```

前端应用将在 `http://localhost:3000` 启动。

#### 3. 访问系统

打开浏览器访问 `http://localhost:3000`

**默认账号**：
- 管理员：`admin / 123456`
- 测试用户：`test / 123456`

## 功能模块

### 1. 用户管理
- 用户注册/登录
- 个人信息管理
- 权限管理（管理员/普通用户）

### 2. 图片动作分析
- 上传健身动作图片
- YOLO姿态检测
- 关键角度计算
- AI动作评估（可选）
- 查看历史分析记录

### 3. 视频动作分析
- 上传健身动作视频
- 逐帧姿态检测
- 自动动作计数
- 生成标注视频
- 查看分析记录

### 4. 实时检测
- 摄像头实时姿态检测
- 实时动作计数
- 保存关键帧快照
- AI快照分析
- 查看检测历史

### 5. 健身计划管理
- 创建健身计划
- 设定目标体重
- AI生成饮食计划
- 体重记录追踪

### 6. 管理员功能
- 用户管理
- 用户状态控制
- 查看所有用户计划

## 数据库结构

系统使用SQLite数据库，包含以下核心表：

- `user` - 用户表
- `fitness_plan` - 健身计划表
- `diet_plan` - 饮食计划表
- `exercise_plan` - 锻炼计划表
- `weight_record` - 体重记录表
- `food_analysis` - 食物分析表
- `image_record` - 图片分析记录表
- `video_record` - 视频分析记录表
- `camera_session_record` - 摄像头会话记录表
- `camera_snapshot` - 摄像头快照表

详细的数据库设计请参考 `4数据库开发文档.md`

## 项目结构

```
smart-fitness-web/
├── web-flask/              # 后端服务
│   ├── algo/              # 算法模块
│   │   ├── llm/           # AI大模型
│   │   └── pose/          # 姿态识别
│   ├── routes/            # 路由模块
│   ├── utils/             # 工具模块
│   ├── file_store/        # 文件存储
│   ├── weights/           # 模型权重
│   ├── app.py             # 主程序
│   └── requirements.txt   # Python依赖
│
├── web-vue/               # 前端应用
│   ├── src/
│   │   ├── api/          # API接口
│   │   ├── views/        # 页面组件
│   │   ├── stores/       # 状态管理
│   │   └── router/       # 路由配置
│   └── package.json      # Node依赖
│
└── README.md             # 项目说明
```

## 注意事项

1. **YOLO模型**：需要下载 `yolo11n-pose.pt` 模型文件并放置到 `web-flask/weights/` 目录
2. **API密钥**：需要在阿里云百炼平台获取API密钥，并配置到环境变量
3. **摄像头权限**：实时检测功能需要浏览器允许访问摄像头
4. **浏览器兼容**：建议使用Chrome/Edge浏览器
5. **视频文件大小**：建议视频文件不超过100MB

## API接口文档

### 用户接口
- `POST /api/user/login` - 登录
- `POST /api/user/register` - 注册
- `GET /api/user/info` - 获取用户信息
- `PUT /api/user/update` - 更新用户信息

### 健身计划接口
- `GET /api/fitness/plans` - 获取计划列表
- `POST /api/fitness/plans` - 创建计划
- `POST /api/fitness/diet-plans` - 生成饮食计划

### 图片分析接口
- `POST /api/image/analyze` - 分析图片
- `GET /api/image/records` - 获取记录

### 视频分析接口
- `POST /api/video/analyze` - 分析视频
- `GET /api/video/records` - 获取记录

### 实时检测接口
- `POST /api/camera/sessions` - 创建会话
- `POST /api/camera/sessions/:id/process-frame` - 处理帧
- `POST /api/camera/sessions/:id/snapshot` - 保存快照
- `POST /api/camera/sessions/:id/end` - 结束会话

## 开发团队

本项目为智能健身辅助系统的完整实现。

## License

MIT License

## 致谢

- Ultralytics YOLO - 姿态估计模型
- 阿里云百炼 - AI大模型服务
- Element Plus - UI组件库
