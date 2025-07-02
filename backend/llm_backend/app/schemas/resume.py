from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
from datetime import datetime

class ResumeBase(BaseModel):
    resume_name: str = Field(..., max_length=50, description="简历名称")
    resume_url: str = Field(..., max_length=512, description="简历链接")

class ResumeCreate(ResumeBase):
    pass

class ResumeUpdate(BaseModel):
    resume_name: Optional[str] = Field(None, max_length=50)
    resume_url: Optional[str] = Field(None, max_length=512)

class ResumeResponse(ResumeBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True 