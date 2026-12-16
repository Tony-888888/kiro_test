"""
视频API路由
"""
import os
import shutil
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.config import settings
from app.models.video import Video, VideoStatus
from app.schemas.video import VideoResponse, VideoListResponse
from app.services.video_service import VideoService
from app.services.ffmpeg_service import FFmpegService

router = APIRouter()


@router.post("/upload", response_model=dict)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    上传视频文件
    """
    # 检查文件扩展名
    file_ext = file.filename.split('.')[-1].lower()
    if file_ext not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=400,
            detail=f"File type .{file_ext} not allowed. Allowed types: {', '.join(settings.allowed_extensions_list)}"
        )
    
    # 检查文件大小
    file.file.seek(0, 2)  # 移动到文件末尾
    file_size = file.file.tell()
    file.file.seek(0)  # 重置到文件开头
    
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE} bytes"
        )
    
    # 生成唯一文件名
    import uuid
    filename = f"{uuid.uuid4()}.{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    
    # 保存文件
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # 创建视频记录
    video = VideoService.create_video(
        db=db,
        filename=filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=file_size
    )
    
    # 更新状态为已上传
    VideoService.update_video_status(db, video.id, VideoStatus.UPLOADED)
    
    # 后台任务:获取视频元数据
    background_tasks.add_task(
        process_video_metadata,
        db,
        video.id,
        file_path
    )
    
    return {
        "video_id": video.id,
        "filename": video.filename,
        "status": video.status,
        "message": "Video uploaded successfully"
    }


def process_video_metadata(db: Session, video_id: int, file_path: str):
    """
    处理视频元数据(后台任务)
    """
    # 创建新的数据库会话
    from app.core.database import SessionLocal
    db_session = SessionLocal()
    
    try:
        # 更新状态为预检查
        VideoService.update_video_status(db_session, video_id, VideoStatus.PRECHECK)
        
        # 获取视频信息
        video_info = FFmpegService.get_video_info(file_path)
        
        if video_info:
            # 更新视频元数据
            VideoService.update_video_metadata(
                db_session,
                video_id,
                duration_ms=video_info['duration_ms'],
                width=video_info['width'],
                height=video_info['height'],
                fps=video_info['fps'],
                codec=video_info['codec']
            )
            
            # 计算文件哈希
            sha256 = VideoService.calculate_file_hash(file_path)
            VideoService.update_video_metadata(db_session, video_id, sha256=sha256)
            
            # 更新状态为已上传(可以进行下一步处理)
            VideoService.update_video_status(db_session, video_id, VideoStatus.UPLOADED)
        else:
            VideoService.update_video_status(
                db_session,
                video_id,
                VideoStatus.FAILED,
                error_message="Failed to get video metadata"
            )
    except Exception as e:
        VideoService.update_video_status(
            db_session,
            video_id,
            VideoStatus.FAILED,
            error_message=str(e)
        )
    finally:
        db_session.close()


@router.get("/", response_model=VideoListResponse)
async def list_videos(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    获取视频列表
    """
    videos, total = VideoService.get_videos(db, skip=skip, limit=limit)
    return VideoListResponse(
        total=total,
        videos=[VideoResponse.from_orm(v) for v in videos]
    )


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: int,
    db: Session = Depends(get_db)
):
    """
    获取视频详情
    """
    video = VideoService.get_video(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return VideoResponse.from_orm(video)


@router.delete("/{video_id}")
async def delete_video(
    video_id: int,
    db: Session = Depends(get_db)
):
    """
    删除视频
    """
    video = VideoService.get_video(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    success = VideoService.delete_video(db, video_id)
    if success:
        return {"message": "Video deleted successfully"}
    else:
        raise HTTPException(status_code=500, detail="Failed to delete video")
