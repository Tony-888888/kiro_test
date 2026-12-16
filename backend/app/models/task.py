"""
任务模型
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class TaskStatus(str, enum.Enum):
    """任务状态枚举"""
    CREATED = "CREATED"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    PARTIAL_SUCCEEDED = "PARTIAL_SUCCEEDED"
    FAILED = "FAILED"
    CANCELED = "CANCELED"


class TaskType(str, enum.Enum):
    """任务类型枚举"""
    ANALYSIS = "ANALYSIS"  # 完整分析任务
    TRANSCODE = "TRANSCODE"  # 转码任务
    ASR = "ASR"  # 语音识别任务
    KEYFRAME = "KEYFRAME"  # 关键帧提取任务
    SHOT = "SHOT"  # 分镜检测任务
    AUDIO = "AUDIO"  # 音频分析任务


class Task(Base):
    """任务表"""
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    task_type = Column(String(50), default=TaskType.ANALYSIS, nullable=False)
    status = Column(String(50), default=TaskStatus.CREATED, nullable=False)
    progress = Column(Float, default=0.0)
    retry_count = Column(Integer, default=0)
    error_code = Column(String(50), nullable=True)
    error_message = Column(Text, nullable=True)
    config = Column(JSON, nullable=True)  # 任务配置
    result = Column(JSON, nullable=True)  # 任务结果
    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    video = relationship("Video", backref="tasks")
    
    def __repr__(self):
        return f"<Task(id={self.id}, video_id={self.video_id}, status={self.status})>"


class SubTask(Base):
    """子任务表"""
    __tablename__ = "subtasks"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    module = Column(String(50), nullable=False)  # ASR, KEYFRAME, SHOT, AUDIO
    status = Column(String(50), default=TaskStatus.CREATED, nullable=False)
    progress = Column(Float, default=0.0)
    retry_count = Column(Integer, default=0)
    error_code = Column(String(50), nullable=True)
    error_message = Column(Text, nullable=True)
    result = Column(JSON, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    task = relationship("Task", backref="subtasks")
    
    def __repr__(self):
        return f"<SubTask(id={self.id}, task_id={self.task_id}, module={self.module}, status={self.status})>"
