import os
import hashlib
import logging
import tempfile
from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.document import Document, DocumentStatus
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.core.config import settings
import alibabacloud_oss_v2 as oss
from app.models.resume import Resume
from app.schemas.resume import ResumeResponse

# Configure logging
logger = logging.getLogger(__name__)

class ProfileService:
    def __init__(self, db: AsyncSession, user_id: int):
        self.db = db
        self.user_id = user_id
        self.region = os.getenv('OSS_REGION', 'cn-beijing')
        self.bucket = os.getenv('OSS_BUCKET', 'find-job')
        self.endpoint = os.getenv('OSS_ENDPOINT', 'oss-cn-beijing.aliyuncs.com')

    def _get_oss_client(self):
        credentials_provider = oss.credentials.EnvironmentVariableCredentialsProvider()
        cfg = oss.config.load_default()
        cfg.credentials_provider = credentials_provider
        cfg.region = self.region
        if self.endpoint:
            cfg.endpoint = self.endpoint
        return oss.Client(cfg)

    async def list_resumes(self) -> List[ResumeResponse]:
        result = await self.db.execute(
            select(Resume).where(Resume.user_id == self.user_id)
        )
        resumes = result.scalars().all()
        return [ResumeResponse.model_validate(resume) for resume in resumes]

    async def upload_resume(self, file, filename: str, file_size: int, file_type: str) -> ResumeResponse:
        # 计算文件hash
        file_hash = hashlib.md5(file).hexdigest()
        key = f"{file_hash}_{filename}"
        client = self._get_oss_client()
        # 上传到OSS
        result = client.put_object(oss.PutObjectRequest(
            bucket=self.bucket,
            key=key,
            body=file,
        ))
        file_url = f"https://{self.bucket}.{self.endpoint}/{key}"
        # 存储到数据库
        resume = Resume(
            user_id=self.user_id,
            resume_name=filename,
            resume_url=file_url,
        )
        self.db.add(resume)
        await self.db.commit()
        await self.db.refresh(resume)
        return ResumeResponse.model_validate(resume)

    async def delete_resume(self, doc_id: int):
        result = await self.db.execute(
            select(Resume).where(Resume.id == doc_id, Resume.user_id == self.user_id)
        )
        doc = result.scalar_one_or_none()
        if not doc:
            raise Exception('简历不存在')
        # 删除OSS对象
        client = self._get_oss_client()
        # 从resume_url中提取key
        key = doc.resume_url.split('/')[-1]
        result = client.delete_object(oss.DeleteObjectRequest(
            bucket=self.bucket,
            key=key,
        ))
        # 使用logging记录删除操作的详细信息
        logger.info(
            'Delete resume operation completed - '
            f'status_code: {result.status_code}, '
            f'request_id: {result.request_id}, '
            f'version_id: {result.version_id}, '
            f'delete_marker: {result.delete_marker}'
        )
        await self.db.delete(doc)  # 使用 delete() 方法
        await self.db.commit()     # 提交事务
        return True

    async def get_resume_url(self, doc_id: int) -> str:
        result = await self.db.execute(
            select(Resume).where(Resume.id == doc_id, Resume.user_id == self.user_id)
        )
        doc = result.scalar_one_or_none()
        if not doc:
            raise Exception('简历不存在')
        # doc.resume_url 已经是完整的URL，直接返回即可
        return doc.resume_url
    
    async def get_resume_name(self, doc_id: int) -> str:
        result = await self.db.execute(
            select(Resume).where(Resume.id == doc_id, Resume.user_id == self.user_id)
        )
        doc = result.scalar_one_or_none()
        if not doc:
            raise Exception('简历不存在')
        return doc.resume_name

    async def download_resume_to_tmp(self, doc_id: int) -> str:
        result = await self.db.execute(
            select(Resume).where(Resume.id == doc_id, Resume.user_id == self.user_id)
        )
        doc = result.scalar_one_or_none()
        if not doc:
            raise Exception("简历不存在")

        key = doc.resume_url.rsplit("/", 1)[-1]
        client = self._get_oss_client()

         # 1. 设定目标目录
        target_dir = os.path.join(
            os.path.dirname(__file__),  # 当前py文件目录
            "mock_interview", "resumes"
        )
        os.makedirs(target_dir, exist_ok=True)  # 确保目录存在

        # 2. 提取原始文件后缀
        _, ext = os.path.splitext(doc.resume_name or key)  # 优先用数据库里的原始文件名
        if not ext:
            ext = ".tmp"  # 没有后缀时兜底

        try:
            logger.info(f"Attempting to download resume {doc_id} with key '{key}' from bucket '{self.bucket}'")
            oss_obj = client.get_object(oss.GetObjectRequest(bucket=self.bucket, key=key))
            data: bytes = oss_obj.body.read()

            # 3. 在目标目录下创建带后缀的临时文件
            tmp_file = tempfile.NamedTemporaryFile(delete=False, dir=target_dir, suffix=ext)
            tmp_file.write(data)
            tmp_file.close()
            logger.info(f"Successfully downloaded resume {doc_id} to temporary file {tmp_file.name}")
            return tmp_file.name
        except Exception as e:
            logger.error(
                f"Failed to download resume {doc_id} with key '{key}'. "
                f"The file may not exist in OSS bucket '{self.bucket}' or there might be a network issue. "
                f"Underlying error: {e}"
            )
            raise Exception(f"无法从云端存储下载简历文件 (ID: {doc_id})，请检查文件是否存在。") from e
