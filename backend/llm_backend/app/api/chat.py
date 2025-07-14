from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.agent.stream_agent import StreamAgentGraph  # 新增导入
from app.schemas.agent import AgentState
from fastapi.responses import StreamingResponse

router = APIRouter()

# 全局单例
stream_agent_graph = StreamAgentGraph()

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

@router.post("/message/stream")
async def chat_message_stream(req: ChatMessageRequest):
    """
    流式返回 AI 回复，直接对接 StreamAgentGraph
    """
    async def event_stream():
        async for chunk in stream_agent_graph.stream_invoke(
            req.message,
            user=req.user,
            conversation_id=req.conversation_id,
        ):
            yield chunk
    return StreamingResponse(event_stream(), media_type="text/plain")


@router.post("/message", response_model=ChatMessageResponse)
async def chat_message(req: ChatMessageRequest):
    try:
        # 这里保留原有 main_agent 的同步回复逻辑
        from app.services.agent.main_agent import get_graph_instance
        agent = await get_graph_instance()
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