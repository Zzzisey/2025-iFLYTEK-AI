import asyncio
import logging
from app.core.database import engine, Base
from app.core.config import settings
from app.models import (
    User, UserStatus, Enterprise, Folder, job_tag, Tag, 
    Job, JobStatus, EducationLevel, Resume, Conversation, 
    ConversationType, Message, MessageType, Document, DocumentStatus
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_database_setup():
    """测试数据库设置"""
    try:
        logger.info("开始测试数据库连接...")
        
        # 测试数据库连接
        async with engine.begin() as conn:
            await conn.execute("SELECT 1")
        logger.info("数据库连接成功")
        
        # 创建所有表
        logger.info("开始创建数据库表...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("数据库表创建成功")
        
        # 检查表是否存在
        async with engine.begin() as conn:
            result = await conn.execute("SHOW TABLES")
            tables = [row[0] for row in result.fetchall()]
            logger.info(f"数据库中的表: {tables}")
        
        return True
        
    except Exception as e:
        logger.error(f"数据库设置失败: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    asyncio.run(test_database_setup()) 