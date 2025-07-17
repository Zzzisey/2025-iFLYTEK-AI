from datetime import datetime
from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, func, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base

class InterviewReport(Base):
    __tablename__ = 'interview_report'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(Integer, ForeignKey('interview_sessions.id', ondelete="CASCADE"), nullable=False, comment="关联的面试会话ID")
    qa_json = Column(JSON, nullable=False, comment='完整问答记录(JSON格式)')
    content = Column(Text, nullable=False, comment="面试报告内容(Markdown格式)")
    create_time = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        comment="创建时间"
    )

    # 定义关系
    interview_session = relationship("InterviewSession", back_populates="reports")
    
    def __repr__(self):
        return f"<InterviewReport(id={self.id}, interview_id={self.interview_id})>"
