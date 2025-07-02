from sqlalchemy import Column, BigInteger, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class MessageType(enum.Enum):
    TEXT = 'text'
    INTERVIEW = 'interview'
    CONSULTATION = 'consultation'

class Message(Base):
    """
    消息表模型
    存储对话中的具体消息内容
    """
    __tablename__ = "message"

    id = Column(BigInteger, primary_key=True, comment="消息唯一ID")
    conversation_id = Column(
        BigInteger,
        ForeignKey("conversation.id", ondelete="CASCADE"),
        nullable=False,
        comment="对话ID"
    )
    sender = Column(
        String(50),
        nullable=False,
        comment="发送方"
    )
    content = Column(
        Text,
        nullable=False,
        comment="消息内容"
    )
    sent_time = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        comment="发送时间"
    )
    message_type = Column(
        Enum(MessageType),
        nullable=False,
        server_default="text",
        comment="消息类型"
    )

    # 关系定义
    conversation = relationship("Conversation", back_populates="messages")

    def __repr__(self):
        return f"<Message(id={self.id}, type={self.message_type}, time={self.sent_time})>"