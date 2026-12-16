"""
视频相关的Pydantic模型
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class VideoBase(BaseModel):
    """视频基础模型"""
    filename: str
    original_filename: str


class VideoCreate(VideoBase):
    """创建视频请求"""
    pass


class VideoResponse(VideoBase):
    """视频响应模型"""
    id: int
    file_size: int
    duration_ms: Optional[int] = None
    width: Optional[int] = None
    height: Optional[int] = None
    fps: Optional[int] = None
    codec: Optional[str] = None
    sha256: Optional[str] = None
    status: str
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class VideoUploadResponse(BaseModel):
    """视频上传响应"""
    video_id: int
    upload_url: str
    status: str


class VideoListResponse(BaseModel):
    """视频列表响应"""
    total: int
    videos: List[VideoResponse]
