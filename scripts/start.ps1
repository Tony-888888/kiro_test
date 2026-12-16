# VD_CJ 项目启动脚本 (Windows PowerShell)

Write-Host "=== VD_CJ 视频拆解应用启动脚本 ===" -ForegroundColor Green

# 检查 Python
Write-Host "`n检查 Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "Python 版本: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "错误: 未找到 Python,请先安装 Python 3.9+" -ForegroundColor Red
    exit 1
}

# 检查 Node.js
Write-Host "`n检查 Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "Node.js 版本: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "错误: 未找到 Node.js,请先安装 Node.js 16+" -ForegroundColor Red
    exit 1
}

# 检查 FFmpeg
Write-Host "`n检查 FFmpeg..." -ForegroundColor Yellow
try {
    $ffmpegVersion = ffmpeg -version 2>&1 | Select-String "ffmpeg version"
    Write-Host "FFmpeg: $ffmpegVersion" -ForegroundColor Green
} catch {
    Write-Host "错误: 未找到 FFmpeg,请先安装 FFmpeg 并添加到系统PATH" -ForegroundColor Red
    exit 1
}

# 启动后端
Write-Host "`n启动后端服务..." -ForegroundColor Yellow
Set-Location backend

# 检查虚拟环境
if (-not (Test-Path "venv")) {
    Write-Host "创建虚拟环境..." -ForegroundColor Yellow
    python -m venv venv
}

# 激活虚拟环境
Write-Host "激活虚拟环境..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# 安装依赖
Write-Host "安装后端依赖..." -ForegroundColor Yellow
pip install -r requirements.txt

# 启动后端服务(新窗口)
Write-Host "启动后端服务..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .\venv\Scripts\Activate.ps1; python -m app.main"

# 返回项目根目录
Set-Location ..

# 启动前端
Write-Host "`n启动前端服务..." -ForegroundColor Yellow
Set-Location frontend

# 安装依赖
if (-not (Test-Path "node_modules")) {
    Write-Host "安装前端依赖..." -ForegroundColor Yellow
    npm install
}

# 启动前端服务(新窗口)
Write-Host "启动前端服务..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; npm run dev"

# 返回项目根目录
Set-Location ..

Write-Host "`n=== 服务启动完成 ===" -ForegroundColor Green
Write-Host "后端服务: http://localhost:8000" -ForegroundColor Cyan
Write-Host "前端服务: http://localhost:3000" -ForegroundColor Cyan
Write-Host "API文档: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "`n按任意键退出..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
