from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class InterviewBase(BaseModel):
    pattern: int = Field(..., description="1: 模拟模式, 0: 练习模式")
    user_id: int = Field(..., description="用户ID")
    resume_id: int = Field(..., description="简历ID")
    job_id: int = Field(..., description="职位ID")

class InterviewCreate(InterviewBase):
    pass

class InterviewUpdate(BaseModel):
    pattern: Optional[int] = None
    user_id: Optional[int] = None
    resume_id: Optional[int] = None
    job_id: Optional[int] = None

class InterviewResponse(InterviewBase):
    id: int
    create_time: datetime
    # report: Optional["InterviewReportResponse"] = None  # 可选，避免循环引用

    class Config:
        from_attributes = True 