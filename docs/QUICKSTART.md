# 快速启动指南

## 方式一:使用启动脚本(推荐)

直接运行启动脚本,自动检查环境并启动服务:

```powershell
cd d:\kiro_test\CHAI_VD\scripts
.\start.ps1
```

脚本会自动:
1. 检查 Python、Node.js、FFmpeg 是否已安装
2. 创建 Python 虚拟环境
3. 安装所有依赖
4. 在新窗口中启动后端服务
5. 在新窗口中启动前端服务

启动完成后:
- 前端界面: http://localhost:3000
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 方式二:手动启动

### 1. 启动后端

```powershell
cd d:\kiro_test\CHAI_VD\backend

# 创建虚拟环境(首次运行)
python -m venv venv

# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 安装依赖(首次运行或依赖更新时)
pip install -r requirements.txt

# 启动服务
python -m app.main
```

后端启动成功后会显示:
```
🚀 VD_CJ v1.0.0 started
📁 Upload directory: .\uploads
📁 Storage directory: .\storage
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 2. 启动前端

打开新的PowerShell窗口:

```powershell
cd d:\kiro_test\CHAI_VD\frontend

# 安装依赖(首次运行)
npm install

# 启动开发服务器
npm run dev
```

前端启动成功后会显示:
```
VITE v5.0.6  ready in xxx ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
```

## 环境要求

确保已安装以下软件:

1. **Python 3.9+**
   - 下载: https://www.python.org/downloads/
   - 安装时勾选 "Add Python to PATH"

2. **Node.js 16+**
   - 下载: https://nodejs.org/
   - 推荐 LTS 版本

3. **FFmpeg**
   - 下载: https://ffmpeg.org/download.html
   - 安装后添加到系统 PATH
   - 验证: `ffmpeg -version`

## 验证安装

打开 PowerShell,运行以下命令验证:

```powershell
# 检查 Python
python --version

# 检查 Node.js
node --version

# 检查 FFmpeg
ffmpeg -version
```

## 快速测试

1. 打开浏览器访问 http://localhost:3000
2. 点击左侧菜单"视频上传"
3. 上传一个测试视频(建议小文件,如10-30秒)
4. 上传成功后点击"创建分析任务"
5. 点击左侧菜单"任务列表"查看任务进度
6. 等待任务完成(ASR任务约需2秒模拟时间)

## 查看结果

任务完成后,拆解结果存储在 `backend/storage/` 目录:

```
backend/storage/
├── audio/
│   ├── {video_id}_audio.wav        # 提取的音频
│   ├── {video_id}_transcript.json  # ASR转录结果
│   └── {video_id}.srt              # SRT字幕文件
└── frames/
    └── {video_id}/
        ├── frame_0001.jpg          # 关键帧图片
        ├── frame_0002.jpg
        └── thumbnail.jpg           # 缩略图
```

## 常见问题

### 1. 端口被占用

错误: `Address already in use`

解决:
- 后端: 修改 `backend/app/main.py` 中的 `port=8000`
- 前端: 修改 `frontend/vite.config.js` 中的 `port: 3000`

### 2. FFmpeg 未找到

错误: `FileNotFoundError: ffmpeg not found`

解决:
- 确保 FFmpeg 已安装
- 确保 FFmpeg 在系统 PATH 中
- 或在 `backend/.env` 中指定路径:
  ```
  FFMPEG_PATH=C:\path\to\ffmpeg.exe
  FFPROBE_PATH=C:\path\to\ffprobe.exe
  ```

### 3. 依赖安装失败

Python 依赖:
```powershell
# 升级 pip
python -m pip install --upgrade pip

# 重新安装
pip install -r requirements.txt
```

Node.js 依赖:
```powershell
# 清除缓存
npm cache clean --force

# 删除 node_modules
Remove-Item -Recurse -Force node_modules

# 重新安装
npm install
```

### 4. 权限错误

如果遇到权限错误,以管理员身份运行 PowerShell

## 下一步

- 查看 [README.md](../README.md) 了解项目详情
- 查看 [DEVELOPMENT.md](./DEVELOPMENT.md) 了解开发指南
- 查看 API 文档: http://localhost:8000/docs

## 获取帮助

如遇问题,请检查:
1. 所有依赖是否正确安装
2. 服务是否正常启动
3. 查看控制台错误信息
4. 查看日志文件: `backend/logs/`
