import uuid
from sqlalchemy import Column, Integer, String, JSON, ForeignKey, DateTime, func, Text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(36), unique=True, index=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("job.id", ondelete="CASCADE"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resume.id", ondelete="CASCADE"), nullable=False)
    
    status = Column(String(50), default="ongoing")  # e.g., "ongoing", "finished", "error"
    
    interview_log = Column(JSON, default=[])
    last_question = Column(Text, default="请做一下自我介绍。")
    text_context = Column(Text)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    user = relationship("User")
    job = relationship("Job")
    resume = relationship("Resume")
    reports = relationship("InterviewReport", back_populates="interview_session", cascade="all, delete-orphan")
