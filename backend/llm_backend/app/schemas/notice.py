from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class NoticeBase(BaseModel):
    type: int = Field(..., description="1: 面试报告通知, 0: 系统通知")
    content_id: int = Field(..., description="内容ID (interview_report.id)")
    user_id: int = Field(..., description="用户ID")
    status: int = Field(default=0, description="0: 未读, 1: 已读")

class NoticeCreate(NoticeBase):
    pass

class NoticeUpdate(BaseModel):
    type: Optional[int] = None
    content_id: Optional[int] = None
    user_id: Optional[int] = None
    status: Optional[int] = None

class NoticeResponse(NoticeBase):
    id: int
    create_time: datetime
    # report: Optional["InterviewReportResponse"] = None

    class Config:
        from_attributes = True 