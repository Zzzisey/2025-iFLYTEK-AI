from datetime import datetime
from sqlalchemy import Column, BigInteger, SmallInteger, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Interview(Base):
    __tablename__ = 'interview'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    pattern = Column(SmallInteger, nullable=False)  # 1: 模拟模式, 0: 练习模式
    user_id = Column(BigInteger, ForeignKey('user.id'), nullable=False)
    resume_id = Column(BigInteger, ForeignKey('resume.id'), nullable=False)
    job_id = Column(BigInteger, ForeignKey('job.id'), nullable=False)
    create_time = Column(
        DateTime, 
        nullable=False, 
        server_default=func.now(), 
        comment="创建时间"
    )
    
    # 定义关系
    report = relationship("InterviewReport", back_populates="interview", uselist=False)
    
    def __repr__(self):
        return f"<Interview(id={self.id}, pattern={self.pattern}, user_id={self.user_id})>"