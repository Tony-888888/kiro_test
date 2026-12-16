"""
模型模块初始化
"""
from app.models.video import Video, VideoStatus
from app.models.task import Task, SubTask, TaskStatus, TaskType
from app.models.document import Document

__all__ = [
    "Video", "VideoStatus",
    "Task", "SubTask", "TaskStatus", "TaskType",
    "Document"
]
