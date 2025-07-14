from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.agent.main_agent import get_graph_instance
from app.schemas.agent import AgentState

router = APIRouter()

class ChatMessageRequest(BaseModel):
    message: str
    mode: str  # "global" | "job" | "folder"
    jobs: Optional[List[str]] = None  # 岗位id列表
    folders: Optional[List[str]] = None  # 文件夹id列表
    user: str
    conversation_id: str

class ChatMessageResponse(BaseModel):
    reply: str
    mode: str
    conversation_id: str

@router.post("/message", response_model=ChatMessageResponse)
async def chat_message(req: ChatMessageRequest):
    try:
        agent = await get_graph_instance()
        # 只传递 id 数组
        response = await agent.process_message(
            req.message,
            user_id=req.user,
            conversation_id=req.conversation_id,
            mode=req.mode,
            jobs=req.jobs,
            folders=req.folders
        )
        return ChatMessageResponse(reply=response, mode=req.mode, conversation_id=req.conversation_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}") 