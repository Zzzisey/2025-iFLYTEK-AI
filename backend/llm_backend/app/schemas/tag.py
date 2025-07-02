from pydantic import BaseModel, Field
from typing import Optional, List

class TagBase(BaseModel):
    name: str = Field(..., max_length=50, description="标签名称")

class TagCreate(TagBase):
    pass

class TagUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=50)

class TagResponse(TagBase):
    id: int

    class Config:
        from_attributes = True 