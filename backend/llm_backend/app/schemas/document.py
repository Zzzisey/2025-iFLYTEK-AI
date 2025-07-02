from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class DocumentStatus(str, Enum):
    ACTIVE = 'active'
    DELETED = 'deleted'
    EXPIRED = 'expired'

class DocumentBase(BaseModel):
    file_name: str = Field(..., max_length=200, description="原始文件名")
    file_path: str = Field(..., max_length=500, description="服务器存储路径")
    file_size: int = Field(..., ge=0, description="文件大小（字节）")
    file_type: str = Field(..., max_length=50, description="文件类型")
    status: DocumentStatus = Field(default=DocumentStatus.ACTIVE, description="文档状态")

class DocumentCreate(DocumentBase):
    conv_id: Optional[int] = Field(None, description="对话ID")

class DocumentUpdate(BaseModel):
    file_name: Optional[str] = Field(None, max_length=200)
    file_path: Optional[str] = Field(None, max_length=500)
    file_size: Optional[int] = Field(None, ge=0)
    file_type: Optional[str] = Field(None, max_length=50)
    status: Optional[DocumentStatus] = None
    conv_id: Optional[int] = None

class DocumentResponse(DocumentBase):
    id: int
    user_id: int
    conv_id: Optional[int]
    upload_time: datetime

    class Config:
        from_attributes = True 