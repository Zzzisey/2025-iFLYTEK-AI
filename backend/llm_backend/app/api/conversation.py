from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from app.models.conversation import Conversation
from app.core.database import get_db
from app.core.security import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

router = APIRouter()

@router.post("/")
async def create_conversation(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    try:
        conv = Conversation(
            user_id=current_user.id,
            status="ongoing",
            has_attachments=False
        )
        db.add(conv)
        await db.commit()
        await db.refresh(conv)
        return {"conversation_id": conv.id}
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": str(e)})

@router.get("/")
async def list_conversations(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    try:
        result = await db.execute(select(Conversation).where(Conversation.user_id == current_user.id))
        conversations = result.scalars().all()
        return {"conversations": [{"id": c.id, "created_at": c.create_time.isoformat() if hasattr(c, 'create_time') else None} for c in conversations]}
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": str(e)}) 