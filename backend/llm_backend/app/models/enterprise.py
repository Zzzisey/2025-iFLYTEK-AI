from sqlalchemy import Column, BigInteger, String, Text, UniqueConstraint, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Enterprise(Base):
    """
    企业表模型
    存储招聘企业的详细信息
    """
    __tablename__ = "enterprise"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="企业唯一ID")
    name = Column(
        String(100),
        nullable=False,
        index=True,  # 添加索引加速名称搜索
        comment="企业名称"
    )
    industry = Column(
        String(50),
        nullable=True,
        comment="行业（如'互联网'、'金融'）"
    )
    scale = Column(
        String(50),
        nullable=True,  # 允许为空
        comment="企业规模（如'100-499人'）"
    )
    description = Column(
        Text,
        nullable=True,
        comment="企业简介（富文本内容）"
    )
    # 自动时间戳（推荐添加）
    created_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        comment="创建时间"
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
        comment="最后更新时间"
    )

    # 关系定义 - 使用字符串引用避免循环导入
    jobs = relationship("Job", back_populates="enterprise", lazy="dynamic")

    # 表级约束
    __table_args__ = (
        # 企业名称唯一约束（根据业务需求决定）
        UniqueConstraint('name', name='uq_enterprise_name'),
    )

    def __repr__(self):
        return f"<Enterprise(id={self.id}, name='{self.name}')>"