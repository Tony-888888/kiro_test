"""
应用配置模块
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用基础配置
    APP_NAME: str = "VD_CJ"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-change-in-production"
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./vd_cj.db"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # 存储配置
    UPLOAD_DIR: str = "./uploads"
    STORAGE_DIR: str = "./storage"
    MAX_UPLOAD_SIZE: int = 2147483648  # 2GB
    ALLOWED_EXTENSIONS: str = "mp4,avi,mov,mkv,flv,wmv"
    
    # FFmpeg配置
    FFMPEG_PATH: str = "ffmpeg"
    FFPROBE_PATH: str = "ffprobe"
    
    # 任务配置
    MAX_CONCURRENT_TASKS: int = 10
    TASK_TIMEOUT: int = 3600
    
    # ASR配置
    ASR_MODEL: str = "whisper-tiny"
    ASR_LANGUAGE: str = "zh"
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """获取允许的文件扩展名列表"""
        return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(',')]
    
    def create_directories(self):
        """创建必要的目录"""
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)
        os.makedirs(self.STORAGE_DIR, exist_ok=True)
        os.makedirs(os.path.join(self.STORAGE_DIR, "videos"), exist_ok=True)
        os.makedirs(os.path.join(self.STORAGE_DIR, "frames"), exist_ok=True)
        os.makedirs(os.path.join(self.STORAGE_DIR, "audio"), exist_ok=True)
        os.makedirs(os.path.join(self.STORAGE_DIR, "documents"), exist_ok=True)
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()

# 初始化时创建目录
settings.create_directories()
