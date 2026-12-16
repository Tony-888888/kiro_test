"""
任务服务模块
"""
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models.task import Task, SubTask, TaskStatus, TaskType
from app.models.video import Video, VideoStatus


class TaskService:
    """任务服务"""
    
    @staticmethod
    def create_task(
        db: Session,
        video_id: int,
        task_type: TaskType = TaskType.ANALYSIS,
        config: Optional[Dict[str, Any]] = None
    ) -> Task:
        """创建任务"""
        task = Task(
            video_id=video_id,
            task_type=task_type,
            status=TaskStatus.CREATED,
            config=config or {}
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        
        # 创建子任务
        modules = config.get('modules', ['asr', 'keyframes']) if config else ['asr', 'keyframes']
        for module in modules:
            subtask = SubTask(
                task_id=task.id,
                module=module.upper(),
                status=TaskStatus.CREATED
            )
            db.add(subtask)
        
        db.commit()
        db.refresh(task)
        
        return task
    
    @staticmethod
    def update_task_status(
        db: Session,
        task_id: int,
        status: TaskStatus,
        progress: Optional[float] = None,
        error_code: Optional[str] = None,
        error_message: Optional[str] = None
    ) -> Optional[Task]:
        """更新任务状态"""
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            task.status = status
            if progress is not None:
                task.progress = progress
            if error_code:
                task.error_code = error_code
            if error_message:
                task.error_message = error_message
            db.commit()
            db.refresh(task)
        return task
    
    @staticmethod
    def update_subtask_status(
        db: Session,
        subtask_id: int,
        status: TaskStatus,
        progress: Optional[float] = None,
        result: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None
    ) -> Optional[SubTask]:
        """更新子任务状态"""
        subtask = db.query(SubTask).filter(SubTask.id == subtask_id).first()
        if subtask:
            subtask.status = status
            if progress is not None:
                subtask.progress = progress
            if result:
                subtask.result = result
            if error_message:
                subtask.error_message = error_message
            db.commit()
            db.refresh(subtask)
        return subtask
    
    @staticmethod
    def get_task(db: Session, task_id: int) -> Optional[Task]:
        """获取任务"""
        return db.query(Task).filter(Task.id == task_id).first()
    
    @staticmethod
    def get_tasks(
        db: Session,
        video_id: Optional[int] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[Task], int]:
        """获取任务列表"""
        query = db.query(Task)
        
        if video_id:
            query = query.filter(Task.video_id == video_id)
        if status:
            query = query.filter(Task.status == status)
        
        total = query.count()
        tasks = query.offset(skip).limit(limit).all()
        return tasks, total
    
    @staticmethod
    def calculate_task_progress(task: Task) -> float:
        """计算任务总进度"""
        if not task.subtasks:
            return 0.0
        
        total_progress = sum(st.progress for st in task.subtasks)
        return total_progress / len(task.subtasks)
