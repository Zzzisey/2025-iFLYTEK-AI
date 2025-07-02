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
from sqlalchemy import func, insert
from app.models.job_tag import job_tag
from sqlalchemy.orm import selectinload

router = APIRouter()

@router.get("/", response_model=List[JobResponse])
async def list_jobs(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    result = await db.execute(
        select(Job).options(selectinload(Job.tags)).where(Job.user_id == current_user.id)
    )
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
    job_data = job_in.model_dump(exclude={"tag_ids", "tag_names"})
    # 1. 先创建岗位，拿到job.id
    job = Job(**job_data, user_id=current_user.id, created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    db.add(job)
    await db.flush()  # 确保 job.id 存在

    # 2. 处理标签
    all_tag_names = set(job_in.tag_names or [])
    if job_in.tag_ids:
        tags_by_id = await db.execute(select(Tag).where(Tag.id.in_(job_in.tag_ids)))
        for tag in tags_by_id.scalars().all():
            all_tag_names.add(tag.name)
    tag_ids = set(job_in.tag_ids or [])
    if all_tag_names:
        # 查询已存在的标签
        existing_tags_result = await db.execute(select(Tag).where(Tag.name.in_(all_tag_names)))
        existing_tags = existing_tags_result.scalars().all()
        existing_tag_names = {tag.name for tag in existing_tags}
        existing_tag_ids = {tag.id for tag in existing_tags}
        new_tag_names = all_tag_names - existing_tag_names
        # 新增不存在的标签
        new_tag_ids = set()
        for name in new_tag_names:
            # 再查一遍数据库，防止并发/唯一约束冲突
            tag = (await db.execute(select(Tag).where(Tag.name == name))).scalar_one_or_none()
            if tag:
                new_tag_ids.add(tag.id)
            else:
                new_tag = Tag(name=name)
                db.add(new_tag)
                await db.flush()
                await db.refresh(new_tag)
                new_tag_ids.add(new_tag.id)
        tag_ids.update(existing_tag_ids)
        tag_ids.update(new_tag_ids)
    # 3. 插入 job_tag 关联
    if tag_ids:
        # 校验 tag_id 是否真实存在于 tag 表
        valid_tag_ids = set()
        if tag_ids:
            tags_in_db = await db.execute(select(Tag.id).where(Tag.id.in_(tag_ids)))
            valid_tag_ids = set(tags_in_db.scalars().all())
        for tag_id in valid_tag_ids:
            await db.execute(insert(job_tag).values(job_id=job.id, tag_id=tag_id))
    await db.commit()
    await db.refresh(job)
    # 重新查询 tags
    tags_result = await db.execute(select(Tag).join(job_tag).where(job_tag.c.job_id == job.id))
    job.tags = tags_result.scalars().all()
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
        if field not in ["tag_ids", "tag_names"]:
            setattr(job, field, value)
    # 处理标签
    all_tag_names = set(job_in.tag_names or [])
    if job_in.tag_ids:
        tags_by_id = await db.execute(select(Tag).where(Tag.id.in_(job_in.tag_ids)))
        for tag in tags_by_id.scalars().all():
            all_tag_names.add(tag.name)
    tag_ids = set(job_in.tag_ids or [])
    if all_tag_names:
        existing_tags_result = await db.execute(select(Tag).where(Tag.name.in_(all_tag_names)))
        existing_tags = existing_tags_result.scalars().all()
        existing_tag_names = {tag.name for tag in existing_tags}
        existing_tag_ids = {tag.id for tag in existing_tags}
        new_tag_names = all_tag_names - existing_tag_names
        new_tag_ids = set()
        for name in new_tag_names:
            tag = (await db.execute(select(Tag).where(Tag.name == name))).scalar_one_or_none()
            if tag:
                new_tag_ids.add(tag.id)
            else:
                new_tag = Tag(name=name)
                db.add(new_tag)
                await db.flush()
                await db.refresh(new_tag)
                new_tag_ids.add(new_tag.id)
        tag_ids.update(existing_tag_ids)
        tag_ids.update(new_tag_ids)
    # 先清空原有标签
    await db.execute(job_tag.delete().where(job_tag.c.job_id == job.id))
    # 重新插入标签
    if tag_ids:
        # 校验 tag_id 是否真实存在于 tag 表
        valid_tag_ids = set()
        if tag_ids:
            tags_in_db = await db.execute(select(Tag.id).where(Tag.id.in_(tag_ids)))
            valid_tag_ids = set(tags_in_db.scalars().all())
        for tag_id in valid_tag_ids:
            await db.execute(insert(job_tag).values(job_id=job.id, tag_id=tag_id))
    await db.commit()
    await db.refresh(job)
    # 重新查询 tags
    tags_result = await db.execute(select(Tag).join(job_tag).where(job_tag.c.job_id == job.id))
    job.tags = tags_result.scalars().all()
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