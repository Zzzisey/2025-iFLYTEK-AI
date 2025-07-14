#!/usr/bin/env python3
"""
简单的Gemini API测试脚本
使用您提供的API密钥进行基本测试
"""

import os
import sys

def test_simple_gemini():
    """简单的Gemini API测试"""
    print("🚀 简单Gemini API测试")
    print("=" * 40)
    
    try:
        # 导入官方API
        from google import genai
        
        # 您的API密钥
        api_key = "AIzaSyCWDevA5uv0XeLKePYYOTd9r-_CWxBukgo"
        
        # 创建客户端
        client = genai.Client(api_key=api_key)
        print("✅ 客户端创建成功")
        
        # 测试1: 基本对话
        print("\n📝 测试1: 基本对话")
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents="Explain how AI works in a few words"
        )
        print(f"✅ 响应: {response.text}")
        
        # 测试2: 中文对话
        print("\n📝 测试2: 中文对话")
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents="你好，请用中文简单介绍一下人工智能"
        )
        print(f"✅ 响应: {response.text}")
        
        # 测试3: 编程问题
        print("\n📝 测试3: 编程问题")
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents="Write a simple Python function to calculate factorial"
        )
        print(f"✅ 响应: {response.text}")
        
        print("\n🎉 所有测试通过！")
        return True
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("请安装官方Gemini库:")
        print("pip install google-genai")
        return False
    except Exception as e:
        print(f"❌ API调用失败: {e}")
        print("请检查:")
        print("1. API密钥是否正确")
        print("2. 网络连接是否正常")
        print("3. 模型名称是否正确")
        return False

def test_available_models():
    """测试可用的模型"""
    print("\n🤖 获取可用模型列表...")
    
    try:
        from google import genai
        
        api_key = "AIzaSyCWDevA5uv0XeLKePYYOTd9r-_CWxBukgo"
        client = genai.Client(api_key=api_key)
        
        # 获取模型列表
        models = client.models.list()
        print("📋 可用模型:")
        for model in models:
            print(f"  - {model.name}")
            
        return True
        
    except Exception as e:
        print(f"❌ 获取模型列表失败: {e}")
        return False

def main():
    """主函数"""
    print("🧪 Gemini API 简单测试")
    print("=" * 50)
    
    # 测试基本功能
    if test_simple_gemini():
        # 测试模型列表
        test_available_models()
    
    print("\n" + "=" * 50)
    print("🎯 测试完成！")
    print("\n📋 下一步:")
    print("1. 如果测试成功，可以开始使用Gemini API")
    print("2. 如果失败，请检查错误信息并解决问题")

if __name__ == "__main__":
    main() 