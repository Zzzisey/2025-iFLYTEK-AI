from sqlalchemy import Column, BigInteger, String, Enum, DateTime, ForeignKey, Index, Integer
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class DocumentStatus(enum.Enum):
    ACTIVE = 'active'
    DELETED = 'deleted'
    EXPIRED = 'expired'

class Document(Base):
    """
    文档表模型
    管理用户上传的各类文件（简历、面试材料等）
    """
    __tablename__ = "document"

    id = Column(BigInteger, primary_key=True, comment="文档唯一ID")
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="用户ID（关联USER表）"
    )
    conv_id = Column(
        BigInteger,
        ForeignKey("conversation.id", ondelete="SET NULL"),
        nullable=True,
        comment="对话ID（关联CONVERSATION表）"
    )
    file_name = Column(
        String(200),
        nullable=False,
        comment="原始文件名（含扩展名）"
    )
    file_path = Column(
        String(500),
        nullable=False,
        comment="服务器存储路径（相对路径）"
    )
    file_size = Column(
        BigInteger,
        nullable=False,
        comment="文件大小（字节）"
    )
    file_type = Column(
        String(50),
        nullable=False,
        comment="文件类型（如'pdf'、'docx'）"
    )
    upload_time = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        comment="上传时间"
    )
    status = Column(
        Enum(DocumentStatus),
        nullable=False,
        server_default="ACTIVE",
        comment="文档状态（active/deleted/expired）"
    )

    # 关系定义
    user = relationship("User", back_populates="documents")
    conversation = relationship("Conversation", back_populates="documents")

    # 表级约束
    __table_args__ = (
        # 添加状态索引便于清理作业
        Index('idx_document_status', 'status'),
    )

    def __repr__(self):
        return f"<Document(id={self.id}, name='{self.file_name}', size={self.file_size} bytes)>"