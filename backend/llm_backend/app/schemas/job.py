from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class EducationLevel(str, Enum):
    associate = "associate"
    bachelor = "bachelor"
    master = "master"
    doctor = "doctor"
    none_ = "none"

class JobStatus(str, Enum):
    TO_DELIVER = '待投递'
    INITIAL_SCREENING = '初筛中'
    WRITTEN_TEST = '笔试中'
    INTERVIEW_1 = '一面中'
    INTERVIEW_2 = '二面中'
    INTERVIEW_N = 'n面中'
    OFFER = 'offer'
    SCREENING_FAILED = '初筛挂'
    TEST_FAILED = '笔试挂'
    INTERVIEW_1_FAILED = '一面挂'
    INTERVIEW_2_FAILED = '二面挂'
    INTERVIEW_N_FAILED = 'n面挂'

# Base schemas
class JobBase(BaseModel):
    position_name: str = Field(..., max_length=100, description="职位名称")
    workplace: str = Field(..., max_length=100, description="工作地点")
    min_salary: int = Field(..., ge=0, description="最低薪资")
    max_salary: int = Field(..., ge=0, description="最高薪资")
    education_level: EducationLevel = Field(..., description="学历要求")
    education_special: Optional[str] = Field(None, max_length=100, description="专业要求")
    responsibilities: str = Field(..., description="工作职责")
    requirement: str = Field(..., description="任职要求")
    user_comment: Optional[str] = Field(None, description="用户备注")

class JobCreate(JobBase):
    enterprise_id: int = Field(..., description="企业ID")
    folder_id: Optional[int] = Field(None, description="文件夹ID")
    tag_ids: Optional[List[int]] = Field(None, description="标签ID列表")
    tag_names: Optional[List[str]] = Field(None, description="新标签名列表")

class JobUpdate(BaseModel):
    position_name: Optional[str] = Field(None, max_length=100)
    workplace: Optional[str] = Field(None, max_length=100)
    min_salary: Optional[int] = Field(None, ge=0)
    max_salary: Optional[int] = Field(None, ge=0)
    education_level: Optional[EducationLevel] = None
    education_special: Optional[str] = Field(None, max_length=100)
    responsibilities: Optional[str] = None
    requirement: Optional[str] = None
    status: Optional[JobStatus] = None
    user_comment: Optional[str] = None
    folder_id: Optional[int] = None
    tag_ids: Optional[List[int]] = None
    tag_names: Optional[List[str]] = None

class JobResponse(JobBase):
    id: int
    enterprise_id: int
    folder_id: Optional[int]
    user_id: int
    status: JobStatus
    created_at: datetime
    updated_at: datetime
    tags: Optional[List["TagResponse"]] = []

    class Config:
        from_attributes = True

# Tag schema (for job tags)
class TagResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

# Update forward references
JobResponse.model_rebuild()
