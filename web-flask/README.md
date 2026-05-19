# 智能健身辅助系统 - 后端服务

基于YOLO11姿态识别和Qwen-VL-Plus的智能健身辅助系统后端服务。

## 功能特性

- ✅ 用户认证与权限管理
- ✅ 7种健身动作识别（俯卧撑、深蹲、引体向上、仰卧起坐、哑铃弯举、肩部推举、哑铃飞鸟）
- ✅ 图片动作分析
- ✅ 视频动作分析与计数
- ✅ 实时摄像头检测
- ✅ AI动作规范性分析
- ✅ 健身计划管理
- ✅ 饮食计划生成
- ✅ 食物识别与营养分析

## 环境要求

- Python 3.8+
- YOLO11模型文件
- 阿里云百炼API密钥

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 下载YOLO模型

下载 `yolo11n-pose.pt` 模型文件并放置到 `weights` 目录：

```bash
# 创建weights目录
mkdir weights

# 下载模型文件（或从官方渠道获取）
# https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n-pose.pt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并配置API密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入您的阿里云百炼API密钥：

```
DASHSCOPE_API_KEY=your-actual-api-key
```

### 4. 启动服务

```bash
python app.py
```

服务将在 `http://0.0.0.0:5040` 启动。

## API接口

### 用户管理

- `POST /api/user/login` - 用户登录
- `POST /api/user/register` - 用户注册
- `GET /api/user/info` - 获取用户信息
- `PUT /api/user/update` - 更新用户信息

### 健身计划

- `GET /api/fitness/plans` - 获取健身计划列表
- `POST /api/fitness/plans` - 创建健身计划
- `GET /api/fitness/plans/:id` - 获取计划详情
- `POST /api/fitness/diet-plans` - 生成饮食计划

### 图片分析

- `POST /api/image/analyze` - 分析图片动作
- `GET /api/image/records` - 获取分析记录

### 视频分析

- `POST /api/video/analyze` - 分析视频动作
- `GET /api/video/records` - 获取分析记录

### 实时检测

- `POST /api/camera/sessions` - 创建检测会话
- `POST /api/camera/sessions/:id/process-frame` - 处理帧
- `POST /api/camera/sessions/:id/snapshot` - 保存快照
- `POST /api/camera/sessions/:id/end` - 结束会话

### 文件管理

- `POST /api/file/upload/image` - 上传图片
- `POST /api/file/upload/video` - 上传视频
- `GET /api/file/view/:bucket/:key` - 查看文件

## 默认账号

- 管理员: `admin / 123456`
- 测试用户: `test / 123456`

## 项目结构

```
web-flask/
├── algo/                   # 算法模块
│   ├── llm/               # AI大模型模块
│   └── pose/              # 姿态识别模块
├── routes/                # 路由模块
├── utils/                 # 工具模块
├── file_store/           # 文件存储目录
├── temp/                 # 临时文件目录
├── weights/              # 模型权重目录
├── app.py                # 主应用
├── config.py             # 配置文件
└── requirements.txt      # 依赖列表
```

## 注意事项

1. 实时检测功能依赖于物理连接的摄像头
2. YOLO模型使用预训练权重，未经过额外训练
3. AI分析使用阿里云百炼Qwen-VL-Plus API
4. 动作计数适用于标准动作场景
5. 建议在生产环境使用HTTPS

## 技术栈

- Flask - Web框架
- SQLite - 数据库
- OpenCV - 图像处理
- Ultralytics - YOLO模型
- DashScope - 阿里云AI服务
- PyJWT - 身份认证

## License

MIT
