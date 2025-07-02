from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Resume(Base):
    """
    简历表模型
    存储用户上传的简历信息
    """
    __tablename__ = "resume"

    id = Column(Integer, primary_key=True, comment="简历唯一ID")
    resume_name = Column(String(50), nullable=False, comment="简历名称")
    resume_url = Column(String(512), nullable=False, comment="简历链接") 
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False,
        comment="用户ID"
    )

    # 表级约束
    __table_args__ = (
        # 确保同一用户下的简历名称不重复
        UniqueConstraint("user_id", "resume_name", name="uq_user_resume_name"),

        # 确保单个简历URL唯一（全系统唯一）
        UniqueConstraint("resume_url", name="uq_resume_url"),
    )

    user = relationship("User", back_populates="resumes")

    # 自动时间戳
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

    def __repr__(self):
        return f"<Resume(id={self.id}, name='{self.resume_name}', user_id={self.user_id})>"
    


    