#!/usr/bin/env python3
"""
API测试脚本
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_health_check():
    """测试健康检查"""
    print("🔍 测试健康检查...")
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health")
        if response.status_code == 200:
            print("✅ 健康检查通过")
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False

def test_register():
    """测试用户注册"""
    print("\n📝 测试用户注册...")
    register_data = {
        "username": "testuser",
        "email": "test@example.com",
        "phone": "13800138000",
        "password": "testpassword",
        "confirm_password": "testpassword"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=register_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("✅ 用户注册成功")
            return True
        else:
            print(f"❌ 用户注册失败: {response.status_code}")
            print(f"错误信息: {response.json()}")
            return False
    except Exception as e:
        print(f"❌ 用户注册异常: {e}")
        return False

def test_login():
    """测试用户登录"""
    print("\n🔐 测试用户登录...")
    login_data = {
        "email": "test@example.com",
        "password": "testpassword"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 用户登录成功")
            print(f"Token: {data['access_token'][:20]}...")
            return data['access_token']
        else:
            print(f"❌ 用户登录失败: {response.status_code}")
            print(f"错误信息: {response.json()}")
            return None
    except Exception as e:
        print(f"❌ 用户登录异常: {e}")
        return None

def test_get_current_user(token):
    """测试获取当前用户信息"""
    print("\n👤 测试获取当前用户信息...")
    
    try:
        response = requests.get(
            f"{BASE_URL}/auth/me",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        )
        
        if response.status_code == 200:
            user_data = response.json()
            print("✅ 获取用户信息成功")
            print(f"用户名: {user_data['username']}")
            print(f"邮箱: {user_data['email']}")
            return True
        else:
            print(f"❌ 获取用户信息失败: {response.status_code}")
            print(f"错误信息: {response.json()}")
            return False
    except Exception as e:
        print(f"❌ 获取用户信息异常: {e}")
        return False

def main():
    """主测试函数"""
    print("🧪 开始API测试...")
    print("=" * 50)
    
    # 等待服务器启动
    print("⏳ 等待服务器启动...")
    time.sleep(2)
    
    # 测试健康检查
    if not test_health_check():
        print("❌ 服务器未启动或健康检查失败")
        return
    
    # 测试注册
    if not test_register():
        print("❌ 注册测试失败")
        return
    
    # 测试登录
    token = test_login()
    if not token:
        print("❌ 登录测试失败")
        return
    
    # 测试获取用户信息
    if not test_get_current_user(token):
        print("❌ 获取用户信息测试失败")
        return
    
    print("\n🎉 所有测试通过！")
    print("=" * 50)
    print("📚 API文档: http://localhost:8000/docs")
    print("🔍 健康检查: http://localhost:8000/health")

if __name__ == "__main__":
    main() 