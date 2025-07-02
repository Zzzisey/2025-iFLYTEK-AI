#!/usr/bin/env python3

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("开始测试schemas...")

try:
    print("1. 测试用户schema...")
    from app.schemas.user import UserCreate
    print("✅ 用户schema导入成功")
    
    print("2. 测试职位schema...")
    from app.schemas.job import JobCreate
    print("✅ 职位schema导入成功")
    
    print("3. 测试企业schema...")
    from app.schemas.enterprise import EnterpriseCreate
    print("✅ 企业schema导入成功")
    
    print("4. 测试文件夹schema...")
    from app.schemas.folder import FolderCreate
    print("✅ 文件夹schema导入成功")
    
    print("5. 测试简历schema...")
    from app.schemas.resume import ResumeCreate
    print("✅ 简历schema导入成功")
    
    print("6. 测试对话schema...")
    from app.schemas.conversation import ConversationCreate
    print("✅ 对话schema导入成功")
    
    print("7. 测试消息schema...")
    from app.schemas.message import MessageCreate
    print("✅ 消息schema导入成功")
    
    print("8. 测试标签schema...")
    from app.schemas.tag import TagCreate
    print("✅ 标签schema导入成功")
    
    print("9. 测试文档schema...")
    from app.schemas.document import DocumentCreate
    print("✅ 文档schema导入成功")
    
    print("10. 测试通用schema...")
    from app.schemas.common import ResponseBase
    print("✅ 通用schema导入成功")
    
    print("\n🎉 所有schemas测试通过！")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc() 