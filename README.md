# VD_CJ - 视频拆解应用

## 项目简介

VD_CJ 是一个视频结构化拆解平台,可以将视频自动拆解为文字、视频帧、分镜、音频等结构化结果,便于后期查找和复用。

## 当前功能(M0-M1阶段)

### 已实现功能

1. **视频上传**
   - 支持常见视频格式(mp4, avi, mov, mkv, flv, wmv)
   - 文件大小限制(2GB)
   - 自动提取视频元数据(时长、分辨率、帧率、编码格式)

2. **视频管理**
   - 视频列表查看
   - 视频详情查看
   - 视频删除

3. **任务管理**
   - 创建视频分析任务
   - 查看任务状态和进度
   - 任务重试(失败任务)

4. **基础拆解功能**
   - ASR语音识别(简化版模拟)
   - 关键帧提取
   - 音频提取

5. **Web界面**
   - 视频上传页面
   - 视频列表页面
   - 任务列表页面

## 技术栈

### 后端
- **框架**: FastAPI (Python)
- **数据库**: SQLite (开发环境)
- **任务队列**: Background Tasks (简化版)
- **视频处理**: FFmpeg

### 前端
- **框架**: Vue 3
- **UI组件库**: Element Plus
- **构建工具**: Vite

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 16+
- FFmpeg (已安装并添加到系统PATH)

### 后端启动

```bash
cd backend

# 创建虚拟环境(可选)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 启动服务
python -m app.main
```

后端服务将在 http://localhost:8000 启动

API文档: http://localhost:8000/docs

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 http://localhost:3000 启动

## 使用流程

1. 打开浏览器访问 http://localhost:3000
2. 在"视频上传"页面上传视频文件
3. 上传成功后,点击"创建分析任务"
4. 在"任务列表"页面查看任务进度
5. 任务完成后,可查看拆解结果(当前阶段结果存储在后端storage目录)

## 项目结构

```
CHAI_VD/
├── backend/                 # 后端代码
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据库模型
│   │   ├── schemas/        # Pydantic模型
│   │   ├── services/       # 业务逻辑
│   │   └── main.py         # 应用入口
│   ├── uploads/            # 上传文件临时目录
│   ├── storage/            # 拆解结果存储目录
│   │   ├── videos/         # 视频文件
│   │   ├── frames/         # 关键帧图片
│   │   ├── audio/          # 音频文件和字幕
│   │   └── documents/      # 资料文档
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── components/     # Vue组件
│   │   ├── pages/          # 页面组件
│   │   ├── services/       # API服务
│   │   └── main.js         # 应用入口
│   └── package.json        # Node依赖
├── docs/                   # 文档
├── scripts/                # 脚本工具
└── README.md               # 项目说明
```

## 下一步开发计划

### M2阶段: MVP多模态(2-3周)

1. **集成真实ASR服务**
   - 集成Whisper模型或第三方ASR API
   - 提升语音识别准确率

2. **完善关键帧提取**
   - 支持场景变化检测
   - 支持分镜边界提取

3. **基础分镜功能**
   - 镜头边界检测
   - 生成分镜表

4. **时间轴对齐**
   - 将文本、帧、分镜统一对齐
   - 提供时间轴预览界面

5. **结果导出**
   - JSON/CSV导出
   - SRT/VTT字幕导出
   - 分镜表导出

### M3阶段: 校正与导出(2周)

1. **人工校正功能**
   - 文本编辑
   - 分镜调整
   - 版本管理

2. **检索功能**
   - 关键词检索
   - 时间范围检索

3. **完善导出功能**
   - 多格式导出
   - 批量导出

### M4阶段: 资料管理(2周)

1. **资料分类存储**
   - 自动生成资料文档
   - 分类标签体系
   - 资料库管理页面

2. **资料检索**
   - 多维度检索
   - 资料预览

3. **批量导出**
   - 资料文档打包
   - 按分类导出

## 注意事项

1. **当前ASR服务为简化版本**,仅用于演示,在生产环境中需要集成真实的ASR服务
2. **数据库使用SQLite**,仅适用于开发和测试,生产环境建议使用PostgreSQL
3. **任务队列为后台任务**,在生产环境建议使用Celery+Redis
4. **文件存储为本地存储**,生产环境建议使用对象存储服务

## 开发团队

VD_CJ 开发团队

## 许可证

MIT License
