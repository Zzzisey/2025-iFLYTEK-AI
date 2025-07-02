from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class EnterpriseBase(BaseModel):
    name: str = Field(..., max_length=100, description="企业名称")
    industry: Optional[str] = Field(None,max_length=50, description="行业")
    scale: Optional[str] = Field(None, max_length=50, description="企业规模")
    description: Optional[str] = Field(None, description="企业简介")

class EnterpriseCreate(EnterpriseBase):
    pass

class EnterpriseUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    industry: Optional[str] = Field(None, max_length=50)
    scale: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None

class EnterpriseResponse(EnterpriseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True 