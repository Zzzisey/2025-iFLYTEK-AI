from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class InterviewReportBase(BaseModel):
    interview_id: int = Field(..., description="面试ID")
    content: str = Field(..., description="MD格式的文本")

class InterviewReportCreate(InterviewReportBase):
    pass

class InterviewReportUpdate(BaseModel):
    content: Optional[str] = None

class InterviewReportResponse(InterviewReportBase):
    id: int
    create_time: datetime
    # interview: Optional["InterviewResponse"] = None
    # notices: Optional[List["NoticeResponse"]] = []

    class Config:
        from_attributes = True 