#!/usr/bin/env python3
"""
数据库重置脚本
用于删除现有表并重新创建，确保表结构与模型定义一致
"""

import asyncio
import logging
from sqlalchemy import text
from app.core.database import engine, Base
from app.models import (
    User, UserStatus, Enterprise, Folder, job_tag, Tag, 
    Job, JobStatus, EducationLevel, Resume, Conversation, 
    ConversationType, Message, MessageType, Document, DocumentStatus
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def reset_database():
    """重置数据库：删除所有表并重新创建"""
    try:
        logger.info("开始重置数据库...")
        
        # 删除所有表
        async with engine.begin() as conn:
            logger.info("删除现有表...")
            
            # 获取所有表名
            result = await conn.execute(text("SHOW TABLES"))
            tables = [row[0] for row in result.fetchall()]
            
            # 禁用外键检查
            await conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            
            # 删除所有表
            for table in tables:
                logger.info(f"删除表: {table}")
                await conn.execute(text(f"DROP TABLE IF EXISTS `{table}`"))
            
            # 启用外键检查
            await conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
            
            logger.info("所有表已删除")
        
        # 重新创建所有表
        async with engine.begin() as conn:
            logger.info("重新创建表...")
            await conn.run_sync(Base.metadata.create_all)
            logger.info("所有表已重新创建")
        
        logger.info("数据库重置完成！")
        
    except Exception as e:
        logger.error(f"数据库重置失败: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(reset_database()) 