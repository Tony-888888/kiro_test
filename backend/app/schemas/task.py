"""
任务相关的Pydantic模型
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class TaskBase(BaseModel):
    """任务基础模型"""
    video_id: int


class TaskCreate(TaskBase):
    """创建任务请求"""
    modules: List[str] = ["asr", "keyframes", "shots", "audio"]
    config: Optional[Dict[str, Any]] = None


class SubTaskResponse(BaseModel):
    """子任务响应"""
    id: int
    module: str
    status: str
    progress: float
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class TaskResponse(TaskBase):
    """任务响应模型"""
    id: int
    task_type: str
    status: str
    progress: float
    retry_count: int
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    result: Optional[Dict[str, Any]] = None
    subtasks: List[SubTaskResponse] = []
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    """任务列表响应"""
    total: int
    tasks: List[TaskResponse]
