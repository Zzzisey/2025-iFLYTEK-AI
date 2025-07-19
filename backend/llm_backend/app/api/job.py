from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import shutil
import os
import pandas as pd
from app.services.mock_interview.resume_utils import extract_text_from_word_via_com, pdf_to_images, ocr_image
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.job import Job, JobStatus, EducationLevel
from app.models.tag import Tag
from app.schemas.job import JobCreate, JobUpdate, JobResponse
from typing import List
from datetime import datetime
from app.models.enterprise import Enterprise
from app.models.folder import Folder
from sqlalchemy import func, insert
from app.models.job_tag import job_tag
from sqlalchemy.orm import selectinload
from app.services.mock_interview.extract_job_service import extract_job_info_from_text
from pydantic import BaseModel
import re

router = APIRouter()

def parse_salary(salary_str: str | None) -> int:
    """
    从多种格式的薪资字符串中解析出数值（单位：元/月）。
    支持格式如: "15K-25K", "1.5万-2.5万", "3-5万元", "面议", "15000-25000", "20万/年"
    """
    if not salary_str or "面议" in salary_str:
        return 0

    salary_str = salary_str.lower().replace(" ", "")
    
    # 统一单位为元
    if 'k' in salary_str:
        multiplier = 1
        salary_str = salary_str.replace('k', '')
    elif '万' in salary_str:
        multiplier = 10
        salary_str = salary_str.replace('万', '')
    else:
        multiplier = 1

    # 年薪处理
    if '/年' in salary_str or '年' in salary_str:
        salary_str = salary_str.replace('/年', '').replace('年', '')
        # 假设年薪除以12得到月薪
        # 注意：更复杂的场景可能需要考虑13薪、14薪等，这里简化处理
        annual_multiplier = 1 / 12
    else:
        annual_multiplier = 1

    # 提取数字
    numbers = re.findall(r'\d+\.?\d*', salary_str)
    
    if not numbers:
        return 0

    # 取第一个数字作为代表
    try:
        # 转换成浮点数以支持 "1.5" 这样的格式
        salary_value = float(numbers[0])
        # 计算最终月薪（单位：元）
        monthly_salary = int(salary_value * multiplier * annual_multiplier)
        return monthly_salary
    except (ValueError, IndexError):
        return 0

# 临时文件存储目录
UPLOAD_DIRECTORY = "./tmp_uploads"
os.makedirs(UPLOAD_DIRECTORY, exist_ok=True)

async def extract_text_from_file(file_path: str, content_type: str) -> str:
    """根据文件类型提取文本"""
    text = ""
    file_extension = os.path.splitext(file_path)[1].lower()

    try:
        if "word" in content_type or file_extension == ".docx":
            # resume_utils.py 中的函数需要绝对路径
            abs_path = os.path.abspath(file_path)
            text = await extract_text_from_word_via_com(abs_path)
        elif "pdf" in content_type or file_extension == ".pdf":
            abs_path = os.path.abspath(file_path)
            image_paths = pdf_to_images(abs_path, image_dir=UPLOAD_DIRECTORY)
            text_parts = [ocr_image(img) for img in image_paths]
            text = "\n".join(filter(None, text_parts))
        elif "image" in content_type or file_extension in [".png", ".jpg", ".jpeg"]:
            text = ocr_image(file_path)
        elif "sheet" in content_type or file_extension in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path)
            text = df.to_string()
        elif "csv" in content_type or file_extension == ".csv":
            df = pd.read_csv(file_path)
            text = df.to_string()
        else:
            raise HTTPException(status_code=400, detail=f"不支持的文件类型: {content_type}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件解析失败: {e}")

    if not text.strip():
        raise HTTPException(status_code=400, detail="未能从文件中提取任何文本内容")
        
    return text

@router.post("/extract-from-file")
async def extract_from_file(file: UploadFile = File(...)):
    """从上传的文件中提取岗位信息"""
    temp_file_path = os.path.join(UPLOAD_DIRECTORY, file.filename)
    try:
        # 保存上传文件到临时目录
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 提取文本
        text = await extract_text_from_file(temp_file_path, file.content_type)

        # 使用现有服务进行AI解析
        job_info = extract_job_info_from_text(text)
        return job_info

    except Exception as e:
        # 确保即使出错也返回HTTPException，而不是直接抛出500服务器错误
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"处理文件时发生未知错误: {repr(e)}")
    finally:
        # 清理临时文件
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)


class JobParseRequest(BaseModel):
    text: str
    folder_id: int | None = None

@router.post("/parse-and-create", response_model=JobResponse)
async def parse_and_create_job(request: JobParseRequest, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    try:
        job_info = extract_job_info_from_text(request.text)
        print(job_info)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"AI解析失败: {repr(e)}")


    # 1. 处理公司
    enterprise_name = job_info.get("enterprise")
    if not enterprise_name:
        raise HTTPException(status_code=400, detail="AI未能提取到公司名称")

    enterprise_result = await db.execute(select(Enterprise).where(func.lower(Enterprise.name) == func.lower(enterprise_name)))
    enterprise = enterprise_result.scalar_one_or_none()

    if not enterprise:
        enterprise = Enterprise(name=enterprise_name, industry="未知")
        db.add(enterprise)
        await db.flush()
        await db.refresh(enterprise)
    
    enterprise_id = enterprise.id

    # 2. 准备岗位数据
    # 学历映射
    education_str = job_info.get("education_level", "").lower()
    education_level_enum = EducationLevel.none_
    if "专科" in education_str or "associate" in education_str:
        education_level_enum = EducationLevel.associate
    elif "本科" in education_str or "bachelor" in education_str:
        education_level_enum = EducationLevel.bachelor
    elif "硕士" in education_str or "master" in education_str:
        education_level_enum = EducationLevel.master
    elif "博士" in education_str or "doctor" in education_str:
        education_level_enum = EducationLevel.doctor

        min_salary_str = job_info.get("min_salary")
        max_salary_str = job_info.get("max_salary")

        min_salary = parse_salary(min_salary_str)
        max_salary = parse_salary(max_salary_str)

        # 如果min_salary解析后大于max_salary，进行交换
        if min_salary > 0 and max_salary > 0 and min_salary > max_salary:
            min_salary, max_salary = max_salary, min_salary
        # 如果只解析出一个，另一个为0，则将两者设为相同
        elif min_salary > 0 and max_salary == 0:
            max_salary = min_salary
        elif max_salary > 0 and min_salary == 0:
            min_salary = max_salary

        job_data = {
            "enterprise_id": enterprise_id,
            "folder_id": request.folder_id,
            "position_name": job_info.get("position_name"),
            "workplace": job_info.get("workplace"),
            "min_salary": min_salary,
            "max_salary": max_salary,
            "education_level": education_level_enum,
            "education_special": job_info.get("education_special"),
            "responsibilities": job_info.get("responsibilities"),
            "requirement": job_info.get("requirement"),
            "user_id": current_user.id,
            "status": "TO_DELIVER",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

    # 3. 创建岗位
    job = Job(**job_data)
    db.add(job)
    await db.commit()
    await db.refresh(job)

    # 4. 更新文件夹统计
    if request.folder_id:
        stats = await db.execute(
            select(func.count(Job.id)).where(Job.folder_id == request.folder_id)
        )
        job_num = stats.scalar()
        folder = await db.get(Folder, request.folder_id)
        if folder:
            folder.job_num = job_num or 0
            await db.commit()

    return JobResponse.model_validate(job)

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

class BatchJobCreateRequest(BaseModel):
    jobs: List[dict]
    folder_id: int

@router.post("/batch-create", response_model=List[JobResponse])
async def batch_create_jobs(request: BatchJobCreateRequest, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    created_jobs = []
    for job_info in request.jobs:
        # 1. 处理公司
        enterprise_name = job_info.get("enterprise")
        if not enterprise_name:
            continue # 如果没有公司信息，跳过此条

        enterprise_result = await db.execute(select(Enterprise).where(func.lower(Enterprise.name) == func.lower(enterprise_name)))
        enterprise = enterprise_result.scalar_one_or_none()

        if not enterprise:
            enterprise = Enterprise(name=enterprise_name, industry="未知")
            db.add(enterprise)
            await db.flush()
            await db.refresh(enterprise)
        
        enterprise_id = enterprise.id

        # 2. 准备岗位数据
        education_str = job_info.get("education_level", "").lower()
        education_level_enum = EducationLevel.none_
        if "专科" in education_str or "associate" in education_str:
            education_level_enum = EducationLevel.associate
        elif "本科" in education_str or "bachelor" in education_str:
            education_level_enum = EducationLevel.bachelor
        elif "硕士" in education_str or "master" in education_str:
            education_level_enum = EducationLevel.master
        elif "博士" in education_str or "doctor" in education_str:
            education_level_enum = EducationLevel.doctor

        min_salary_str = job_info.get("min_salary")
        max_salary_str = job_info.get("max_salary")

        min_salary = parse_salary(min_salary_str)
        max_salary = parse_salary(max_salary_str)

        if min_salary > 0 and max_salary > 0 and min_salary > max_salary:
            min_salary, max_salary = max_salary, min_salary
        elif min_salary > 0 and max_salary == 0:
            max_salary = min_salary
        elif max_salary > 0 and min_salary == 0:
            min_salary = max_salary

        job_data = {
            "enterprise_id": enterprise_id,
            "folder_id": request.folder_id,
            "position_name": job_info.get("position_name"),
            "workplace": job_info.get("workplace"),
            "min_salary": min_salary,
            "max_salary": max_salary,
            "education_level": education_level_enum,
            "education_special": job_info.get("education_special"),
            "responsibilities": job_info.get("responsibilities"),
            "requirement": job_info.get("requirement"),
            "user_id": current_user.id,
            "status": "TO_DELIVER",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        # 3. 创建岗位
        job = Job(**job_data)
        db.add(job)
        await db.flush()
        await db.refresh(job)
        created_jobs.append(job)

    await db.commit()

    # 4. 更新文件夹统计
    if request.folder_id:
        stats = await db.execute(
            select(func.count(Job.id)).where(Job.folder_id == request.folder_id)
        )
        job_num = stats.scalar()
        folder = await db.get(Folder, request.folder_id)
        if folder:
            folder.job_num = job_num or 0
            await db.commit()

    # 重新查询以加载关系
    job_ids = [job.id for job in created_jobs]
    final_jobs_result = await db.execute(
        select(Job).options(selectinload(Job.tags)).where(Job.id.in_(job_ids))
    )
    final_jobs = final_jobs_result.unique().scalars().all()

    return [JobResponse.model_validate(job) for job in final_jobs]
