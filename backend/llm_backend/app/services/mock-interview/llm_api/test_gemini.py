#!/usr/bin/env python3
"""
Gemini API集成测试脚本
"""
import os
import sys
from config import Config
from llm_wrapper import get_response, get_response_simple

def test_gemini_api():
    """测试Gemini API功能"""
    print("🧪 开始测试Gemini API集成...")
    
    # 检查API密钥
    if not Config.GEMINI_API_KEY:
        print("❌ 未设置GEMINI_API_KEY环境变量")
        print("请设置环境变量：")
        print("export GEMINI_API_KEY='your_api_key_here'")
        return False
    
    print(f"✅ 使用模型: {Config.GEMINI_MODEL}")
    print(f"✅ API类型: {Config.CURRENT_API}")
    
    # 测试简单响应
    print("\n📝 测试简单响应...")
    try:
        response = get_response_simple("你好，请简单介绍一下自己")
        print(f"✅ 简单响应测试成功: {response[:100]}...")
    except Exception as e:
        print(f"❌ 简单响应测试失败: {e}")
        return False
    
    # 测试带上下文的响应
    print("\n📝 测试带上下文的响应...")
    try:
        context = [
            {"role": "system", "content": "你是一个友好的AI助手"},
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "你好！我是AI助手，很高兴为您服务。"}
        ]
        response = get_response("请继续我们的对话", context)
        print(f"✅ 上下文响应测试成功: {response[:100]}...")
    except Exception as e:
        print(f"❌ 上下文响应测试失败: {e}")
        return False
    
    print("\n🎉 所有测试通过！Gemini API集成成功。")
    return True

def test_api_switching():
    """测试API切换功能"""
    print("\n🔄 测试API切换功能...")
    
    # 保存原始设置
    original_api = Config.CURRENT_API
    
    try:
        # 切换到星火API
        Config.set_current_api("spark")
        print(f"✅ 切换到星火API: {Config.CURRENT_API}")
        
        # 切换回Gemini API
        Config.set_current_api("gemini")
        print(f"✅ 切换回Gemini API: {Config.CURRENT_API}")
        
        print("🎉 API切换测试成功！")
        return True
        
    except Exception as e:
        print(f"❌ API切换测试失败: {e}")
        return False
    finally:
        # 恢复原始设置
        Config.set_current_api(original_api)

def main():
    """主函数"""
    print("🚀 Gemini API集成测试")
    print("=" * 50)
    
    # 测试API切换
    if not test_api_switching():
        return
    
    # 测试Gemini API
    if not test_gemini_api():
        return
    
    print("\n" + "=" * 50)
    print("🎯 测试完成！现在可以开始使用Gemini API了。")
    print("\n📋 使用说明:")
    print("1. 设置环境变量: export GEMINI_API_KEY='your_api_key'")
    print("2. 在代码中导入: from llm_wrapper import get_response")
    print("3. 正常使用: response = get_response(prompt, context)")

if __name__ == "__main__":
    main() 