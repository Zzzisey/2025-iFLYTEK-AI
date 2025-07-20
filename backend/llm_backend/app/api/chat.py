import os
import uuid
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from pydantic import BaseModel
from typing import List, Optional
from app.services.agent.stream_agent import StreamAgentGraph
from app.schemas.agent import AgentState
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.profile_service import ProfileService
from app.services.mock_interview.resume_utils import extract_text_from_resume_auto, extract_text_from_word_via_com, ocr_image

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

@router.post("/extract")
async def extract_text_from_file(
    source: str = Form(...),
    resume_id: Optional[int] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if source == 'resume' and resume_id is not None:
        service = ProfileService(db, current_user.id)
        tmp_path = await service.download_resume_to_tmp(resume_id)
    elif source == 'upload' and file is not None:
        # 创建临时文件
        upload_dir = "tmp_uploads"
        os.makedirs(upload_dir, exist_ok=True)
        # 使用 aiofiles 异步写入
        tmp_path = os.path.join(upload_dir, f"{uuid.uuid4()}_{file.filename}")
        with open(tmp_path, "wb") as buffer:
            buffer.write(await file.read())
    else:
        raise HTTPException(status_code=400, detail="Invalid source or missing parameters.")

    try:
        if tmp_path.lower().endswith((".docx", ".doc")):
            try:
                text = extract_text_from_word_via_com(tmp_path)
            except Exception:
                text = extract_text_from_resume_auto(tmp_path)
        elif tmp_path.lower().endswith(".pdf"):
            text = extract_text_from_resume_auto(tmp_path)
        elif tmp_path.lower().endswith((".png", ".jpg", ".jpeg")):
            text = ocr_image(tmp_path)
        else:
            # 纯文本直接读取
            try:
                with open(tmp_path, "r", encoding='utf-8') as f:
                    text = f.read()
            except UnicodeDecodeError:
                 raise HTTPException(status_code=400, detail="Unsupported file type or encoding.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to extract text: {str(e)}")
    finally:
        # 清理临时文件
        try:
            os.remove(tmp_path)
            if tmp_path.lower().endswith((".docx", ".doc")):
                pdf_path = os.path.splitext(tmp_path)[0] + ".pdf"
                if os.path.exists(pdf_path):
                    os.remove(pdf_path)
            image_dir = "tmp_resume_images"
            if os.path.exists(image_dir):
                for item in os.listdir(image_dir):
                    try:
                        os.remove(os.path.join(image_dir, item))
                    except OSError:
                        pass # Ignore errors if file is in use
        except OSError as e:
            print(f"Error during cleanup: {e}")

    return {"text": text}
