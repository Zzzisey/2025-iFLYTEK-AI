from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.job import Job, JobStatus
from app.models.tag import Tag
from app.schemas.job import JobCreate, JobUpdate, JobResponse
from typing import List
from datetime import datetime
from app.models.enterprise import Enterprise
from app.models.folder import Folder
from sqlalchemy import func

router = APIRouter()

@router.get("/", response_model=List[JobResponse])
async def list_jobs(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    result = await db.execute(select(Job).where(Job.user_id == current_user.id))
    jobs = result.unique().scalars().all()
    return [JobResponse.model_validate(job) for job in jobs]

@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: int, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    job = await db.get(Job, job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="岗位不存在")
    return JobResponse.model_validate(job)

@router.post("/", response_model=JobResponse)
async def create_job(job_in: JobCreate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    job_data = job_in.model_dump(exclude={"tag_ids"})
    job = Job(**job_data, user_id=current_user.id, created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    # 处理标签
    if job_in.tag_ids:
        tags_result = await db.execute(select(Tag).where(Tag.id.in_(job_in.tag_ids)))
        job.tags = tags_result.scalars().all()
    db.add(job)
    await db.commit()
    await db.refresh(job)
    # 新增后更新文件夹统计
    folder_id = job.folder_id
    if folder_id:
        stats = await db.execute(
            select(
                func.count(Job.id)
            ).where(Job.folder_id == folder_id)
        )
        job_num = stats.scalar()
        folder = await db.get(Folder, folder_id)
        if folder:
            folder.job_num = job_num or 0
            await db.commit()
    return JobResponse.model_validate(job)

@router.put("/{job_id}", response_model=JobResponse)
async def update_job(job_id: int, job_in: JobUpdate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    job = await db.get(Job, job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="岗位不存在")
    for field, value in job_in.model_dump(exclude_unset=True).items():
        if field == "status" and value is not None:
            if not isinstance(value, JobStatus):
                value = JobStatus(value)
        setattr(job, field, value)
    # 处理标签
    if job_in.tag_ids is not None:
        tags_result = await db.execute(select(Tag).where(Tag.id.in_(job_in.tag_ids)))
        job.tags = tags_result.scalars().all()
    job.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(job)
    return JobResponse.model_validate(job)

@router.delete("/{job_id}")
async def delete_job(job_id: int, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    job = await db.get(Job, job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="岗位不存在")
    folder_id = job.folder_id
    await db.delete(job)
    await db.commit()
    # 删除后更新文件夹统计
    if folder_id:
        stats = await db.execute(
            select(
                func.count(Job.id)
            ).where(Job.folder_id == folder_id)
        )
        job_num = stats.scalar()
        folder = await db.get(Folder, folder_id)
        if folder:
            folder.job_num = job_num or 0
            await db.commit()
    return {"success": True, "message": "删除成功"} 