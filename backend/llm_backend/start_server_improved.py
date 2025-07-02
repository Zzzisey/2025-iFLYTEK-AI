#!/usr/bin/env python3
"""
改进的求职工作簿 API 服务器启动脚本
"""

import os
import sys
import uvicorn
import asyncio
import signal
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

class GracefulShutdown:
    def __init__(self):
        self.should_exit = False
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        print(f"\n🔄 收到信号 {signum}，正在优雅关闭...")
        self.should_exit = True

async def test_database():
    """测试数据库连接"""
    try:
        from app.core.database import test_database_connection
        print("🔍 测试数据库连接...")
        if await test_database_connection():
            print("✅ 数据库连接成功")
            return True
        else:
            print("❌ 数据库连接失败")
            return False
    except Exception as e:
        print(f"❌ 数据库测试异常: {e}")
        return False

async def test_models():
    """测试模型导入"""
    try:
        print("🔍 测试模型导入...")
        from app.models import User, Job, Enterprise
        print("✅ 模型导入成功")
        return True
    except Exception as e:
        print(f"❌ 模型导入失败: {e}")
        return False

async def test_schemas():
    """测试schemas导入"""
    try:
        print("🔍 测试schemas导入...")
        from app.schemas import UserCreate, JobCreate
        print("✅ Schemas导入成功")
        return True
    except Exception as e:
        print(f"❌ Schemas导入失败: {e}")
        return False

def main():
    """启动服务器"""
    print("🚀 启动求职工作簿 API 服务器...")
    print("📍 服务器地址: http://localhost:8000")
    print("📚 API文档: http://localhost:8000/docs")
    print("🔍 健康检查: http://localhost:8000/health")
    print("=" * 50)
    
    # 创建优雅关闭处理器
    shutdown_handler = GracefulShutdown()
    
    try:
        # 运行预检查
        async def preflight_check():
            """预检查"""
            checks = [
                ("数据库连接", test_database),
                ("模型导入", test_models),
                ("Schemas导入", test_schemas),
            ]
            
            for name, check_func in checks:
                if not await check_func():
                    print(f"❌ {name}检查失败，启动中止")
                    return False
            return True
        
        # 执行预检查
        if not asyncio.run(preflight_check()):
            print("❌ 预检查失败，服务器启动中止")
            sys.exit(1)
        
        print("✅ 所有预检查通过")
        print("=" * 50)
        
        # 启动服务器
        config = uvicorn.Config(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info",
            access_log=True,
            loop="asyncio"
        )
        
        server = uvicorn.Server(config)
        
        # 启动服务器
        server.run()
        
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        # 清理资源
        print("🧹 清理资源...")

if __name__ == "__main__":
    main() 