import asyncio
from app.core.config import settings
import asyncpg

async def test_postgres_connection():
    try:
        conn = await asyncpg.connect(
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            database=settings.POSTGRES_DB,
            host=settings.POSTGRES_HOST,
            port=settings.POSTGRES_PORT
        )
        print("PostgreSQL 连接成功，尝试执行 SELECT 1 ...")
        result = await conn.fetchval("SELECT 1;")
        print(f"查询结果: {result}")
        await conn.close()
    except Exception as e:
        import traceback
        print(f"PostgreSQL 连接失败: {type(e).__name__}: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    import sys
    if sys.platform.startswith("win"):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(test_postgres_connection()) 