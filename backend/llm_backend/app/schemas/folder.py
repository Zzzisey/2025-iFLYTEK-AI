from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from decimal import Decimal

class FolderBase(BaseModel):
    folder_name: str = Field(..., max_length=50, description="文件夹名称")

class FolderCreate(FolderBase):
    user_id: Optional[int] = None

class FolderUpdate(BaseModel):
    folder_name: Optional[str] = Field(None, max_length=50)

class FolderResponse(FolderBase):
    id: int
    user_id: int
    job_num: int
    create_time: datetime
    update_time: datetime

    class Config:
        from_attributes = True
