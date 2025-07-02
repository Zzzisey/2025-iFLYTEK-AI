from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.models.enterprise import Enterprise
from app.schemas.enterprise import EnterpriseCreate, EnterpriseResponse
from typing import Optional

router = APIRouter(tags=["enterprise"])

@router.get("/", response_model=EnterpriseResponse)
async def get_enterprise_by_name(name: str = Query(..., description="企业名称"), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Enterprise).where(Enterprise.name == name))
    enterprise = result.scalar_one_or_none()
    if not enterprise:
        raise HTTPException(status_code=404, detail="企业不存在")
    return EnterpriseResponse.model_validate(enterprise)

@router.post("/", response_model=EnterpriseResponse)
async def create_enterprise(enterprise_in: EnterpriseCreate, db: AsyncSession = Depends(get_db)):
    # 检查是否已存在
    result = await db.execute(select(Enterprise).where(Enterprise.name == enterprise_in.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="企业已存在")
    enterprise = Enterprise(**enterprise_in.model_dump())
    db.add(enterprise)
    await db.commit()
    await db.refresh(enterprise)
    return EnterpriseResponse.model_validate(enterprise)

@router.get("/id/{enterprise_id}", response_model=EnterpriseResponse)
async def get_enterprise_by_id(enterprise_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Enterprise).where(Enterprise.id == enterprise_id))
    enterprise = result.scalar_one_or_none()
    if not enterprise:
        raise HTTPException(status_code=404, detail="企业不存在")
    return EnterpriseResponse.model_validate(enterprise) 