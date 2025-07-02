from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.profile_service import ProfileService
from app.schemas.resume import ResumeResponse
from app.core.security import get_current_user
from typing import List
import os
from fastapi.responses import FileResponse

router = APIRouter()

@router.get("/", response_model=List[ResumeResponse])
async def list_resumes(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    service = ProfileService(db, current_user.id)
    return await service.list_resumes()

@router.post("/upload", response_model=ResumeResponse)
async def upload_resume(
    file: UploadFile = File(...), 
    db: AsyncSession = Depends(get_db), 
    current_user=Depends(get_current_user)
    ):
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件不能超过10MB")
    service = ProfileService(db, current_user.id)
    return await service.upload_resume(content, file.filename, len(content), file.filename.split('.')[-1])

@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: int, 
    db: AsyncSession = Depends(get_db), 
    current_user=Depends(get_current_user)
    ):
    service = ProfileService(db, current_user.id)
    await service.delete_resume(resume_id)
    return {"success": True, "message": "删除成功"}


@router.get("/{resume_id}/download")
async def download_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    service = ProfileService(db, current_user.id)

    resume_name = await service.get_resume_name(resume_id)
    if not resume_name:
        raise HTTPException(404, "简历不存在")

    tmp_path = await service.download_resume_to_tmp(resume_id)

    response = FileResponse(
        path=tmp_path,
        filename=resume_name,
        media_type="application/octet-stream",
    )

    async def _cleanup():
        try:
            os.remove(tmp_path)
        except FileNotFoundError:
            pass

    response.background = BackgroundTasks()
    response.background.add_task(_cleanup)
    return response