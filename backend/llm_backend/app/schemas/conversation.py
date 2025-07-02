from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class ConversationType(str, Enum):
    NORMAL = '普通对话'
    MOCK_INTERVIEW = '模拟面试'
    WEB_SEARCH = '联网搜索'

class ConversationBase(BaseModel):
    conversation_type: ConversationType = Field(..., description="对话类型")
    status: str = Field(default="ongoing", max_length=20, description="对话状态")
    has_attachments: bool = Field(..., description="是否有附件")

class ConversationCreate(ConversationBase):
    pass

class ConversationUpdate(BaseModel):
    conversation_type: Optional[ConversationType] = None
    status: Optional[str] = Field(None, max_length=20)
    has_attachments: Optional[bool] = None

class ConversationResponse(ConversationBase):
    id: int
    user_id: int
    create_time: datetime
    update_time: datetime

    class Config:
        from_attributes = True 