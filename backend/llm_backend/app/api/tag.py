from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagResponse

router = APIRouter()

@router.post("/", response_model=TagResponse)
async def create_tag(tag_in: TagCreate, db: AsyncSession = Depends(get_db)):
    # 检查是否已存在
    result = await db.execute(select(Tag).where(Tag.name == tag_in.name))
    tag = result.scalar_one_or_none()
    if tag:
        return TagResponse.model_validate(tag)
    tag = Tag(name=tag_in.name)
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    return TagResponse.model_validate(tag)

@router.get("/", response_model=list[TagResponse])
async def list_tags(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Tag))
    tags = result.scalars().all()
    return [TagResponse.model_validate(tag) for tag in tags] 