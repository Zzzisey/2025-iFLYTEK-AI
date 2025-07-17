from fastapi import APIRouter
from .auth import router as auth_router
from .user import router as user_router
from .resume import router as resume_router
from .job import router as job_router
from .folder import router as folder_router
from .enterprise import router as enterprise_router  # 新增企业API路由
from .tag import router as tag_router
from .chat import router as chat_router
from .conversation import router as conversation_router
from .interview import router as interview_router

# 创建主路由
api_router = APIRouter()

# 包含认证路由
api_router.include_router(auth_router, prefix="/auth", tags=["认证"])
api_router.include_router(user_router, prefix="/user", tags=["用户"])
api_router.include_router(resume_router, prefix="/user/resumes", tags=["简历"])
api_router.include_router(job_router, prefix="/job", tags=["岗位"])
api_router.include_router(folder_router, prefix="/folder", tags=["文件夹"]) 
api_router.include_router(enterprise_router, prefix="/enterprise", tags=["公司"])
api_router.include_router(tag_router, prefix="/tag", tags=["标签"])
api_router.include_router(chat_router, prefix="/chat", tags=["聊天"])
api_router.include_router(conversation_router, prefix="/chat/conversation", tags=["对话"])
api_router.include_router(interview_router, prefix="/interview", tags=["面试"])