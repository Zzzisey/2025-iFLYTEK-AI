from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.folder import Folder
from app.models.job import Job
from app.schemas.folder import FolderCreate, FolderUpdate, FolderResponse
from typing import List
from datetime import datetime

router = APIRouter()

@router.get("/", response_model=List[FolderResponse])
async def list_folders(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    result = await db.execute(select(Folder).where(Folder.user_id == current_user.id))
    folders = result.scalars().all()
    return [FolderResponse.model_validate(folder) for folder in folders]

@router.get("/{folder_id}", response_model=FolderResponse)
async def get_folder(folder_id: int, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    folder = await db.get(Folder, folder_id)
    if not folder or folder.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="文件夹不存在")
    return FolderResponse.model_validate(folder)

@router.post("/", response_model=FolderResponse)
async def create_folder(folder_in: FolderCreate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    folder_data = folder_in.model_dump()
    folder_data['user_id'] = current_user.id
    folder = Folder(**folder_data, create_time=datetime.utcnow(), update_time=datetime.utcnow())
    db.add(folder)
    await db.commit()
    await db.refresh(folder)
    return FolderResponse.model_validate(folder)

@router.put("/{folder_id}", response_model=FolderResponse)
async def update_folder(folder_id: int, folder_in: FolderUpdate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    folder = await db.get(Folder, folder_id)
    if not folder or folder.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="文件夹不存在")
    for field, value in folder_in.model_dump(exclude_unset=True).items():
        setattr(folder, field, value)
    folder.update_time = datetime.utcnow()
    await db.commit()
    await db.refresh(folder)
    return FolderResponse.model_validate(folder)

@router.delete("/{folder_id}")
async def delete_folder(folder_id: int, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    folder = await db.get(Folder, folder_id)
    if not folder or folder.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="文件夹不存在")
    await db.delete(folder)
    await db.commit()
    return {"success": True, "message": "删除成功"}
