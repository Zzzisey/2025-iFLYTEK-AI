#!/usr/bin/env python3

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("开始测试...")

try:
    print("1. 测试配置导入...")
    from app.core.config import settings
    print("✅ 配置导入成功")
    
    print("2. 测试数据库导入...")
    from app.core.database import engine, Base
    print("✅ 数据库导入成功")
    
    print("3. 测试用户服务导入...")
    from app.services.user_service import UserService
    print("✅ 用户服务导入成功")
    
    print("4. 测试认证API导入...")
    from app.api.auth import router
    print("✅ 认证API导入成功")
    
    print("5. 测试主应用导入...")
    from app.main import app
    print("✅ 主应用导入成功")
    
    print("🎉 所有测试通过！")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc() 