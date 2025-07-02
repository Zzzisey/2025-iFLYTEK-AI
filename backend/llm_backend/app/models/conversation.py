from sqlalchemy import Column, BigInteger, Enum, JSON, Boolean, DateTime, ForeignKey, String, Index, Integer
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class ConversationType(enum.Enum):
    NORMAL = '普通对话'
    MOCK_INTERVIEW = '模拟面试'
    WEB_SEARCH = '联网搜索'


class Conversation(Base):
    """
    对话表模型
    存储用户与系统的交互对话记录
    """
    __tablename__ = "conversation"

    id = Column(BigInteger, primary_key=True, comment="对话唯一ID")
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False,
        comment="用户ID（关联USER表）"
    )
    conversation_type = Column(
        Enum(ConversationType),
        nullable=False,
        comment="对话类型"
    )
    status = Column(
        String(20), 
        default="ongoing",
        nullable=False,
        comment="对话状态"
    )
    has_attachments = Column(
        Boolean,
        nullable=False,
        comment="是否有附件（布尔值）"
    )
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

    # 关系定义
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="conversation")

    def __repr__(self):
        return f"<Conversation(id={self.id}, type={self.conversation_type}, status={self.status})>"