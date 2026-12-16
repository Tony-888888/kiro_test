"""
视频服务模块
"""
import os
import hashlib
import shutil
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from app.models.video import Video, VideoStatus
from app.core.config import settings


class VideoService:
    """视频服务"""
    
    @staticmethod
    def calculate_file_hash(file_path: str) -> str:
        """计算文件SHA256哈希"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    @staticmethod
    def check_file_exists(db: Session, sha256: str) -> Optional[Video]:
        """检查文件是否已存在"""
        return db.query(Video).filter(Video.sha256 == sha256).first()
    
    @staticmethod
    def create_video(
        db: Session,
        filename: str,
        original_filename: str,
        file_path: str,
        file_size: int
    ) -> Video:
        """创建视频记录"""
        video = Video(
            filename=filename,
            original_filename=original_filename,
            file_path=file_path,
            file_size=file_size,
            status=VideoStatus.CREATED
        )
        db.add(video)
        db.commit()
        db.refresh(video)
        return video
    
    @staticmethod
    def update_video_status(
        db: Session,
        video_id: int,
        status: VideoStatus,
        error_message: Optional[str] = None
    ) -> Optional[Video]:
        """更新视频状态"""
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            video.status = status
            if error_message:
                video.error_message = error_message
            db.commit()
            db.refresh(video)
        return video
    
    @staticmethod
    def update_video_metadata(
        db: Session,
        video_id: int,
        duration_ms: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        fps: Optional[int] = None,
        codec: Optional[str] = None,
        sha256: Optional[str] = None
    ) -> Optional[Video]:
        """更新视频元数据"""
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            if duration_ms is not None:
                video.duration_ms = duration_ms
            if width is not None:
                video.width = width
            if height is not None:
                video.height = height
            if fps is not None:
                video.fps = fps
            if codec is not None:
                video.codec = codec
            if sha256 is not None:
                video.sha256 = sha256
            db.commit()
            db.refresh(video)
        return video
    
    @staticmethod
    def get_video(db: Session, video_id: int) -> Optional[Video]:
        """获取视频"""
        return db.query(Video).filter(Video.id == video_id).first()
    
    @staticmethod
    def get_videos(db: Session, skip: int = 0, limit: int = 100) -> Tuple[List[Video], int]:
        """获取视频列表"""
        query = db.query(Video)
        total = query.count()
        videos = query.offset(skip).limit(limit).all()
        return videos, total
    
    @staticmethod
    def delete_video(db: Session, video_id: int) -> bool:
        """删除视频"""
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            # 删除文件
            if os.path.exists(video.file_path):
                os.remove(video.file_path)
            
            # 删除数据库记录
            db.delete(video)
            db.commit()
            return True
        return False
