from sqlalchemy import Column, BigInteger, Integer, String, DECIMAL, DateTime, func, Index, ForeignKey
from sqlalchemy.sql import expression
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.user import User

class Folder(Base):
    """
    文件夹模型
    存储岗位分类信息（如"Python开发"、"大厂"等）
    """
    __tablename__ = "folder"
    
    id = Column(BigInteger, primary_key=True, comment="文件夹唯一ID")
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment="用户ID")
    folder_name = Column(String(50), nullable=False, comment="文件夹名称")
    job_num = Column(Integer, nullable=False, server_default=expression.text("0"), comment="岗位数目")
    
    # 时间记录字段
    create_time = Column(
        DateTime, 
        nullable=False, 
        server_default=func.now(), 
        comment="创建时间"
    )
    update_time = Column(
        DateTime, 
        nullable=False, 
        server_default=func.now(), 
        onupdate=func.now(),
        comment="最后更新时间"
    )
    
    # 添加薪资范围检查约束
    __table_args__ = (
        Index('ix_folder_tag_name', 'folder_name'),
    )
    
    # 添加关系定义
    jobs = relationship("Job", back_populates="folder")
    user = relationship("User", back_populates="folders")
    
    def __repr__(self):
        return f"<Folder(id={self.id}, name='{self.folder_name}')>"
