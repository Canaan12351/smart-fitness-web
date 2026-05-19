# 基于YOLO姿态识别+AI大模型分析的健身辅助系统 - 前端

基于Vue 3 + TypeScript + Element Plus的现代化健身辅助系统前端应用。

## 技术栈

- Vue 3.5 (Composition API)
- TypeScript 5.7
- Element Plus 2.9
- Vue Router 4.5
- Pinia 2.3
- Axios 1.7
- ECharts 5.6
- Vite 6.1

## 功能特性

- ✅ 用户登录/注册
- ✅ 图片动作分析上传
- ✅ 图片分析记录查看
- ✅ 视频动作分析上传
- ✅ 视频分析记录查看
- ✅ 实时摄像头检测
- ✅ 实时检测记录查看
- ✅ 健身计划管理
- ✅ 个人中心
- ✅ 用户管理（管理员）

## 安装步骤

### 1. 安装依赖

```bash
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

应用将在 `http://localhost:3000` 启动。

### 3. 构建生产版本

```bash
npm run build
```

## 项目结构

```
web-vue/
├── src/
│   ├── api/              # API接口
│   ├── components/       # 公共组件
│   ├── router/          # 路由配置
│   ├── stores/          # Pinia状态管理
│   ├── types/           # TypeScript类型定义
│   ├── views/           # 页面组件
│   │   ├── admin/       # 管理员页面
│   │   ├── Login.vue    # 登录页
│   │   ├── Register.vue # 注册页
│   │   ├── Layout.vue   # 布局组件
│   │   ├── Dashboard.vue # 首页
│   │   └── ...          # 其他页面
│   ├── App.vue          # 根组件
│   └── main.ts          # 入口文件
├── index.html           # HTML模板
├── package.json         # 依赖配置
├── vite.config.ts       # Vite配置
└── tsconfig.json        # TypeScript配置
```

## 默认账号

- 管理员: `admin / 123456`
- 测试用户: `test / 123456`

## 开发说明

1. 确保后端服务已启动（默认端口5040）
2. 前端通过Vite代理转发API请求到后端
3. 实时检测功能需要浏览器支持WebRTC
4. 建议使用Chrome/Edge浏览器以获得最佳体验

## 注意事项

- 实时检测需要允许浏览器访问摄像头
- 视频上传建议不超过100MB
- 图片支持jpg/png格式
- AI分析功能需要后端配置API密钥

## License

MIT
