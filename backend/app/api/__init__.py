"""
API路由模块初始化
"""
from fastapi import APIRouter
from app.api.videos import router as videos_router
from app.api.tasks import router as tasks_router

api_router = APIRouter()

api_router.include_router(videos_router, prefix="/videos", tags=["videos"])
api_router.include_router(tasks_router, prefix="/tasks", tags=["tasks"])
