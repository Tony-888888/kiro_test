# 开发指南

## 项目配置

### 后端配置

后端配置文件位于 `backend/.env`,主要配置项:

```env
# 应用配置
APP_NAME=VD_CJ
APP_VERSION=1.0.0
DEBUG=True

# 数据库配置
DATABASE_URL=sqlite:///./vd_cj.db

# 存储配置
UPLOAD_DIR=./uploads
STORAGE_DIR=./storage
MAX_UPLOAD_SIZE=2147483648  # 2GB

# FFmpeg配置
FFMPEG_PATH=ffmpeg
FFPROBE_PATH=ffprobe
```

### 前端配置

前端配置文件位于 `frontend/vite.config.js`,主要配置项:

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

## 数据库模型

### Video (视频表)
- id: 主键
- filename: 系统文件名
- original_filename: 原始文件名
- file_path: 文件路径
- file_size: 文件大小
- duration_ms: 时长(毫秒)
- width/height: 分辨率
- fps: 帧率
- codec: 编码格式
- sha256: 文件哈希
- status: 状态

### Task (任务表)
- id: 主键
- video_id: 关联视频ID
- task_type: 任务类型
- status: 任务状态
- progress: 进度(0-100)
- config: 任务配置
- result: 任务结果

### SubTask (子任务表)
- id: 主键
- task_id: 关联任务ID
- module: 模块名称(ASR/KEYFRAMES/AUDIO)
- status: 子任务状态
- progress: 进度(0-100)
- result: 子任务结果

## API接口

### 视频相关

- `POST /api/v1/videos/upload` - 上传视频
- `GET /api/v1/videos/` - 获取视频列表
- `GET /api/v1/videos/{video_id}` - 获取视频详情
- `DELETE /api/v1/videos/{video_id}` - 删除视频

### 任务相关

- `POST /api/v1/tasks/` - 创建任务
- `GET /api/v1/tasks/` - 获取任务列表
- `GET /api/v1/tasks/{task_id}` - 获取任务详情
- `POST /api/v1/tasks/{task_id}/retry` - 重试任务

## 开发流程

### 1. 添加新的功能模块

1. 在 `backend/app/models/` 创建数据模型
2. 在 `backend/app/schemas/` 创建Pydantic模型
3. 在 `backend/app/services/` 创建业务逻辑
4. 在 `backend/app/api/` 创建API路由
5. 在 `frontend/src/pages/` 创建前端页面

### 2. 数据库迁移

当修改数据模型时:

```bash
cd backend
# 创建迁移脚本
alembic revision --autogenerate -m "描述"

# 执行迁移
alembic upgrade head
```

### 3. 测试

```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm run test
```

## 常见问题

### 1. FFmpeg 未找到

错误: `FileNotFoundError: ffmpeg not found`

解决方案: 
- 安装 FFmpeg
- 将 FFmpeg 添加到系统 PATH
- 或在 `.env` 文件中指定 `FFMPEG_PATH`

### 2. 端口被占用

错误: `Address already in use`

解决方案:
- 修改后端端口: `backend/app/main.py` 中的 `port=8000`
- 修改前端端口: `frontend/vite.config.js` 中的 `port: 3000`

### 3. 文件上传失败

可能原因:
- 文件大小超过限制
- 文件格式不支持
- 上传目录权限问题

解决方案:
- 检查 `.env` 中的 `MAX_UPLOAD_SIZE`
- 检查 `.env` 中的 `ALLOWED_EXTENSIONS`
- 检查 `uploads/` 目录权限

## 部署建议

### 生产环境配置

1. **数据库**: 使用 PostgreSQL
2. **任务队列**: 使用 Celery + Redis
3. **存储**: 使用对象存储服务(S3/OSS)
4. **反向代理**: 使用 Nginx
5. **HTTPS**: 配置 SSL 证书

### Docker 部署

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d
```

## 性能优化

1. **视频处理**
   - 使用任务队列异步处理
   - 分片处理大文件
   - 缓存处理结果

2. **数据库**
   - 添加索引
   - 读写分离
   - 连接池优化

3. **前端**
   - 代码分割
   - 懒加载
   - 图片压缩

## 安全建议

1. **文件上传**
   - 文件类型验证
   - 文件大小限制
   - 病毒扫描

2. **API安全**
   - 身份认证
   - 权限控制
   - 速率限制

3. **数据安全**
   - 敏感信息加密
   - 日志脱敏
   - 定期备份
