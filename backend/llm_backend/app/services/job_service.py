from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.job import Job
from app.schemas.job import JobCreate, JobUpdate
from typing import List, Optional
from datetime import datetime

class JobService:
    def __init__(self, db: AsyncSession, user_id: int):
        self.db = db
        self.user_id = user_id

    async def list_jobs(self) -> List[Job]:
        result = await self.db.execute(select(Job).where(Job.user_id == self.user_id))
        return result.scalars().all()

    async def get_job(self, job_id: int) -> Optional[Job]:
        job = await self.db.get(Job, job_id)
        if job and job.user_id == self.user_id:
            return job
        return None

    async def create_job(self, job_in: JobCreate) -> Job:
        job = Job(
            user_id=self.user_id,
            enterprise_id=job_in.enterprise_id,
            folder_id=job_in.folder_id,
            position_name=job_in.position_name,
            workplace=job_in.workplace,
            min_salary=job_in.min_salary,
            max_salary=job_in.max_salary,
            education_level=job_in.education_level,
            education_special=job_in.education_special,
            responsibilities=job_in.responsibilities,
            requirement=job_in.requirement,
            status="TO_DELIVER",
            user_comment=job_in.user_comment,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def update_job(self, job_id: int, job_in: JobUpdate) -> Optional[Job]:
        job = await self.db.get(Job, job_id)
        if not job or job.user_id != self.user_id:
            return None
        for field, value in job_in.model_dump(exclude_unset=True).items():
            if hasattr(job, field):
                setattr(job, field, value)
        job.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def delete_job(self, job_id: int) -> bool:
        job = await self.db.get(Job, job_id)
        if not job or job.user_id != self.user_id:
            return False
        await self.db.delete(job)
        await self.db.commit()
        return True
