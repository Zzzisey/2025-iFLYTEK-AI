from pydantic import BaseModel, Field
from typing import Generic, TypeVar, Optional, List
from datetime import datetime

# 通用响应模型
class ResponseBase(BaseModel):
    success: bool = True
    message: str = "操作成功"
    timestamp: datetime = Field(default_factory=datetime.now)

# 分页响应模型
T = TypeVar('T')

class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    size: int
    pages: int

    class Config:
        from_attributes = True

# 错误响应模型
class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    error_code: Optional[str] = None
    details: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.now)

# 成功响应模型
class SuccessResponse(BaseModel):
    success: bool = True
    message: str = "操作成功"
    data: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.now)

# 分页查询参数
class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1, description="页码")
    size: int = Field(default=10, ge=1, le=100, description="每页大小")

# 搜索查询参数
class SearchParams(BaseModel):
    keyword: Optional[str] = Field(None, description="搜索关键词")
    sort_by: Optional[str] = Field(None, description="排序字段")
    sort_order: Optional[str] = Field(default="desc", description="排序方向")

# 文件上传响应
class FileUploadResponse(BaseModel):
    file_id: int
    file_name: str
    file_url: str
    file_size: int
    upload_time: datetime

    class Config:
        from_attributes = True 