from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class MessageType(str, Enum):
    TEXT = 'text'
    INTERVIEW = 'interview'
    CONSULTATION = 'consultation'

class MessageBase(BaseModel):
    sender: str = Field(..., max_length=50, description="发送方")
    content: str = Field(..., description="消息内容")
    message_type: MessageType = Field(default=MessageType.TEXT, description="消息类型")

class MessageCreate(MessageBase):
    conversation_id: int = Field(..., description="对话ID")

class MessageUpdate(BaseModel):
    sender: Optional[str] = Field(None, max_length=50)
    content: Optional[str] = None
    message_type: Optional[MessageType] = None

class MessageResponse(MessageBase):
    id: int
    conversation_id: int
    sent_time: datetime

    class Config:
        from_attributes = True 