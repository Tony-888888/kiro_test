"""
任务API路由
"""
import os
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.models.task import Task, TaskStatus, TaskType
from app.models.video import Video, VideoStatus
from app.schemas.task import TaskCreate, TaskResponse, TaskListResponse
from app.services.task_service import TaskService
from app.services.video_service import VideoService
from app.services.ffmpeg_service import FFmpegService
from app.services.asr_service import asr_service

router = APIRouter()


@router.post("/", response_model=dict)
async def create_analysis_task(
    task_create: TaskCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    创建视频分析任务
    """
    # 检查视频是否存在
    video = VideoService.get_video(db, task_create.video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # 检查视频状态
    if video.status not in [VideoStatus.UPLOADED, VideoStatus.SUCCEEDED, VideoStatus.PARTIAL_SUCCEEDED]:
        raise HTTPException(
            status_code=400,
            detail=f"Video status is {video.status}, cannot create task"
        )
    
    # 创建任务
    task = TaskService.create_task(
        db=db,
        video_id=task_create.video_id,
        task_type=TaskType.ANALYSIS,
        config={"modules": task_create.modules}
    )
    
    # 后台执行任务
    background_tasks.add_task(
        execute_analysis_task,
        task.id
    )
    
    return {
        "task_id": task.id,
        "video_id": video.id,
        "status": task.status,
        "message": "Task created successfully"
    }


@router.get("/", response_model=TaskListResponse)
async def list_tasks(
    video_id: int = None,
    status: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    获取任务列表
    """
    tasks, total = TaskService.get_tasks(
        db,
        video_id=video_id,
        status=status,
        skip=skip,
        limit=limit
    )
    return TaskListResponse(
        total=total,
        tasks=[TaskResponse.from_orm(t) for t in tasks]
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    """
    获取任务详情
    """
    task = TaskService.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse.from_orm(task)


@router.post("/{task_id}/retry")
async def retry_task(
    task_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    重试失败的任务
    """
    task = TaskService.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if task.status != TaskStatus.FAILED:
        raise HTTPException(
            status_code=400,
            detail="Only failed tasks can be retried"
        )
    
    # 重置任务状态
    TaskService.update_task_status(db, task_id, TaskStatus.CREATED)
    
    # 重置子任务状态
    for subtask in task.subtasks:
        TaskService.update_subtask_status(db, subtask.id, TaskStatus.CREATED)
    
    # 后台执行任务
    background_tasks.add_task(
        execute_analysis_task,
        task.id
    )
    
    return {"message": "Task retry initiated"}


def execute_analysis_task(task_id: int):
    """
    执行分析任务(后台任务)
    """
    from app.core.database import SessionLocal
    db = SessionLocal()
    
    try:
        task = TaskService.get_task(db, task_id)
        if not task:
            return
        
        video = VideoService.get_video(db, task.video_id)
        if not video:
            return
        
        # 更新任务状态为运行中
        TaskService.update_task_status(db, task_id, TaskStatus.RUNNING)
        VideoService.update_video_status(db, video.id, VideoStatus.RUNNING)
        
        # 处理每个子任务
        success_count = 0
        total_subtasks = len(task.subtasks)
        
        for subtask in task.subtasks:
            try:
                # 更新子任务状态
                TaskService.update_subtask_status(db, subtask.id, TaskStatus.RUNNING, progress=0.0)
                
                # 根据模块类型执行不同的处理
                if subtask.module == "ASR":
                    result = process_asr(db, video)
                elif subtask.module == "KEYFRAMES":
                    result = process_keyframes(db, video)
                elif subtask.module == "AUDIO":
                    result = process_audio(db, video)
                else:
                    result = None
                
                # 更新子任务完成状态
                TaskService.update_subtask_status(
                    db,
                    subtask.id,
                    TaskStatus.SUCCEEDED,
                    progress=100.0,
                    result=result
                )
                success_count += 1
                
            except Exception as e:
                TaskService.update_subtask_status(
                    db,
                    subtask.id,
                    TaskStatus.FAILED,
                    error_message=str(e)
                )
        
        # 更新任务总进度
        total_progress = TaskService.calculate_task_progress(task)
        
        # 确定任务最终状态
        if success_count == total_subtasks:
            task_status = TaskStatus.SUCCEEDED
            video_status = VideoStatus.SUCCEEDED
        elif success_count > 0:
            task_status = TaskStatus.PARTIAL_SUCCEEDED
            video_status = VideoStatus.PARTIAL_SUCCEEDED
        else:
            task_status = TaskStatus.FAILED
            video_status = VideoStatus.FAILED
        
        TaskService.update_task_status(
            db,
            task_id,
            task_status,
            progress=total_progress
        )
        VideoService.update_video_status(db, video.id, video_status)
        
    except Exception as e:
        TaskService.update_task_status(
            db,
            task_id,
            TaskStatus.FAILED,
            error_message=str(e)
        )
    finally:
        db.close()


def process_asr(db, video) -> dict:
    """处理ASR任务"""
    # 创建音频输出目录
    audio_dir = os.path.join(settings.STORAGE_DIR, "audio")
    os.makedirs(audio_dir, exist_ok=True)
    
    # 提取音频
    audio_path = os.path.join(audio_dir, f"{video.filename}_audio.wav")
    success = FFmpegService.extract_audio(video.file_path, audio_path)
    
    if not success:
        raise Exception("Failed to extract audio")
    
    # 执行ASR转录
    segments = asr_service.transcribe(audio_path)
    
    # 保存转录结果
    transcript_path = os.path.join(audio_dir, f"{video.filename}_transcript.json")
    asr_service.save_transcript(segments, transcript_path)
    
    # 生成SRT字幕
    srt_path = os.path.join(audio_dir, f"{video.filename}.srt")
    asr_service.generate_srt(segments, srt_path)
    
    return {
        "audio_path": audio_path,
        "transcript_path": transcript_path,
        "srt_path": srt_path,
        "total_segments": len(segments)
    }


def process_keyframes(db, video) -> dict:
    """处理关键帧提取任务"""
    # 创建帧输出目录
    frames_dir = os.path.join(settings.STORAGE_DIR, "frames", str(video.id))
    os.makedirs(frames_dir, exist_ok=True)
    
    # 提取关键帧
    frames = FFmpegService.extract_keyframes(video.file_path, frames_dir, interval_seconds=5)
    
    # 创建缩略图
    thumbnail_path = os.path.join(frames_dir, "thumbnail.jpg")
    FFmpegService.create_thumbnail(video.file_path, thumbnail_path)
    
    return {
        "frames_dir": frames_dir,
        "frame_count": len(frames),
        "thumbnail_path": thumbnail_path
    }


def process_audio(db, video) -> dict:
    """处理音频分析任务"""
    # 创建音频输出目录
    audio_dir = os.path.join(settings.STORAGE_DIR, "audio")
    os.makedirs(audio_dir, exist_ok=True)
    
    # 提取音频
    audio_path = os.path.join(audio_dir, f"{video.filename}_audio.wav")
    success = FFmpegService.extract_audio(video.file_path, audio_path)
    
    if not success:
        raise Exception("Failed to extract audio")
    
    # 这里可以添加更多音频分析逻辑
    # 例如:音频事件检测、响度分析等
    
    return {
        "audio_path": audio_path,
        "duration_ms": video.duration_ms
    }
