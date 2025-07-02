#!/usr/bin/env python3
"""
简单的数据库连接测试
"""

import asyncio
import aiomysql

async def test_mysql_connection():
    """测试MySQL连接"""
    print("🔍 测试MySQL连接...")
    
    try:
        # 连接参数
        host = "localhost"
        port = 3306
        user = "root"
        password = "1234"
        db = "find_job"
        
        print(f"连接参数: {user}@{host}:{port}/{db}")
        
        # 尝试连接
        conn = await aiomysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            db=db,
            charset='utf8mb4'
        )
        
        print("✅ MySQL连接成功！")
        
        # 测试查询
        async with conn.cursor() as cursor:
            await cursor.execute("SELECT 1")
            result = await cursor.fetchone()
            print(f"✅ 查询测试成功: {result}")
        
        # 关闭连接
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ MySQL连接失败: {e}")
        return False

async def test_sqlite_connection():
    """测试SQLite连接"""
    print("\n🔍 测试SQLite连接...")
    
    try:
        import aiosqlite
        
        # 创建SQLite数据库文件
        db_path = "test.db"
        
        # 连接数据库
        conn = await aiosqlite.connect(db_path)
        print("✅ SQLite连接成功！")
        
        # 测试查询
        async with conn.execute("SELECT 1") as cursor:
            result = await cursor.fetchone()
            print(f"✅ 查询测试成功: {result}")
        
        # 关闭连接
        await conn.close()
        
        # 删除测试文件
        import os
        os.remove(db_path)
        
        return True
        
    except Exception as e:
        print(f"❌ SQLite连接失败: {e}")
        return False

async def main():
    """主测试函数"""
    print("🧪 开始数据库连接测试...")
    print("=" * 50)
    
    # 测试MySQL
    mysql_success = await test_mysql_connection()
    
    # 测试SQLite
    sqlite_success = await test_sqlite_connection()
    
    print("\n" + "=" * 50)
    if mysql_success:
        print("✅ MySQL连接正常，可以使用MySQL数据库")
    else:
        print("❌ MySQL连接失败")
    
    if sqlite_success:
        print("✅ SQLite连接正常，可以使用SQLite数据库")
    else:
        print("❌ SQLite连接失败")
    
    if not mysql_success and not sqlite_success:
        print("❌ 所有数据库连接都失败，请检查配置")
    else:
        print("🎉 至少有一个数据库连接成功！")

if __name__ == "__main__":
    asyncio.run(main()) 