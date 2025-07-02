#!/usr/bin/env python3
"""
数据库连接测试脚本 (修复版)
"""

import sys
import asyncio
from pathlib import Path
from sqlalchemy import text  # 新增：用于包装原始SQL

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent  # 修正：通常需要上溯到项目根目录
sys.path.insert(0, str(project_root))

async def test_database_connection():
    """测试数据库连接"""
    print("🔍 测试数据库连接...")
    
    try:
        # 动态导入配置和引擎（避免循环导入）
        from app.core.config import settings
        print("✅ 配置加载成功")
        print(f"数据库URL: {settings.DATABASE_URL}")
        
        from app.core.database import engine, Base
        print("✅ 数据库引擎创建成功")
        
        # 测试连接
        print("🔄 正在连接数据库...")
        async with engine.begin() as conn:
            # 修复：使用text()包装SQL
            result = await conn.execute(text("SELECT 1"))
            if result.scalar() == 1:
                print("✅ 数据库连接成功！")
            else:
                raise ValueError("测试查询返回异常结果")
            
            # 测试创建表
            print("🔄 测试创建表...")
            await conn.run_sync(Base.metadata.create_all)
            print("✅ 表创建成功！")
            
        return True
        
    except Exception as e:
        print(f"❌ 数据库连接失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 确保引擎关闭
        if 'engine' in locals():
            await engine.dispose()

async def test_user_operations():
    """测试用户操作"""
    print("\n👤 测试用户操作...")
    
    try:
        from app.core.database import get_db
        from app.services.user_service import UserService
        from app.schemas.user import UserCreate
        
        # 获取数据库会话
        async for db in get_db():  # 使用异步生成器
            user_service = UserService(db)
            
            # 测试数据
            test_user_data = UserCreate(
                username="testuser",
                email="test@example.com",
                phone="13800138000",
                password="testpassword",
                confirm_password="testpassword"
            )
            
            # 测试创建用户
            print("🔄 测试创建用户...")
            user = await user_service.create_user(test_user_data)
            print(f"✅ 用户创建成功: {user.username}")
            
            # 测试查询用户
            print("🔄 测试查询用户...")
            found_user = await user_service.get_user_by_email("test@example.com")
            print(f"✅ 用户查询成功: {found_user.username}" if found_user else "❌ 用户查询失败")
            
            # 测试认证
            print("🔄 测试用户认证...")
            auth_user = await user_service.authenticate_user("test@example.com", "testpassword")
            print(f"✅ 用户认证成功: {auth_user.username}" if auth_user else "❌ 用户认证失败")
            
            # 测试后清理
            await db.delete(user)
            await db.commit()
            break
            
        return True
        
    except Exception as e:
        print(f"❌ 用户操作测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主测试函数"""
    print("🧪 开始数据库连接测试...")
    print("=" * 50)
    
    # 测试数据库连接
    if not await test_database_connection():
        print("❌ 数据库连接测试失败")
        return
    
    # 测试用户操作

    
    if not await test_user_operations():
        print("❌ 用户操作测试失败")
        return
    
    print("\n🎉 所有数据库测试通过！")
    print("=" * 50)
    print("🚀 现在可以启动服务器: python start_server.py")

if __name__ == "__main__":
    asyncio.run(main())