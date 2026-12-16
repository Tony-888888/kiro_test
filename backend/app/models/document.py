"""
资料文档模型
"""
from sqlalchemy import Column, Integer, String, BigInteger, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Document(Base):
    """资料文档表"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    doc_type = Column(String(50), nullable=False)  # subtitle, keyframe, shot, audio, export
    file_path = Column(String(500), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    mime_type = Column(String(100), nullable=True)
    tags = Column(JSON, nullable=True)  # ["标签1", "标签2"]
    category_path = Column(String(500), nullable=True)  # "/教育/课程/章节1"
    version = Column(Integer, default=1)
    status = Column(String(50), default="GENERATED")  # GENERATED, CLASSIFIED, UPDATED, ARCHIVED, DELETED
    doc_metadata = Column(JSON, nullable=True)  # 其他元数据
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    video = relationship("Video", backref="documents")
    
    def __repr__(self):
        return f"<Document(id={self.id}, title={self.title}, doc_type={self.doc_type})>"
