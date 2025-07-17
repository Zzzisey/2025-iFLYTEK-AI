from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import logging
from typing import List

from app.core.config import settings
from app.core.database import Base, engine, get_db
from app.core.security import create_access_token, get_current_user
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.user_service import UserService

# 导入所有模型以确保它们被注册到Base.metadata中
from app.models import (
    User, UserStatus, Enterprise, Folder, job_tag, Tag, 
    Job, JobStatus, EducationLevel, Resume, Conversation, 
    ConversationType, Message, MessageType, Document, DocumentStatus
)

from app.api import api_router

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 安全认证
security = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- 启动时 ---
    # 创建数据库表
    logger.info("正在创建/验证数据库表...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("数据库表创建/验证成功。")
    
    yield # 应用运行阶段
    
    # --- 关闭时 ---
    # 关闭数据库连接池
    await engine.dispose()
    logger.info("数据库连接池已关闭。")

# 创建FastAPI应用
app = FastAPI(
    title="Job Management API",
    description="求职管理系统后端API",
    lifespan=lifespan
)

# 确保音频输出目录存在
output_dir = "output"
os.makedirs(output_dir, exist_ok=True)

# 挂载静态文件目录
app.mount("/static/audio", StaticFiles(directory=output_dir), name="static_audio")


# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 健康检查
@app.get("/")
async def root():
    return {"message": "Job Management API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "API is running"}

# 用户注册
@app.post("/api/v1/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate, db=Depends(get_db)):
    """用户注册"""
    try:
        logger.info(f"开始注册用户: {user_data.email}")
        user_service = UserService(db)
        user = await user_service.create_user(user_data)
        logger.info(f"用户注册成功: {user.email}")
        return user
    except ValueError as e:
        logger.warning(f"注册验证失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"注册失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"注册失败: {str(e)}")

# 用户登录
@app.post("/api/v1/auth/login", response_model=TokenResponse)
async def login(user_data: UserLogin, db=Depends(get_db)):
    """用户登录"""
    try:
        user_service = UserService(db)
        user = await user_service.authenticate_user(user_data.email, user_data.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="邮箱或密码错误",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # 创建访问令牌
        access_token = create_access_token(data={"sub": user.email})
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=user.id,
                email=user.email,
                username=user.username,
                phone=user.phone,
                status=user.status.value,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"登录失败: {e}")
        raise HTTPException(status_code=500, detail="登录失败")

# 获取当前用户信息
@app.get("/api/v1/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user=Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user

app.include_router(api_router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
