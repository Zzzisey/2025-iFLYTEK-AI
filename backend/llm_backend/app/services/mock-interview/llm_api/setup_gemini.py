#!/usr/bin/env python3
"""
Gemini API设置脚本
"""
import os
from config import Config

def setup_gemini():
    """设置Gemini API"""
    print("🚀 Gemini API 设置向导")
    print("=" * 50)
    
    # 检查是否已有API密钥
    if Config.GEMINI_API_KEY:
        print(f"✅ 已检测到API密钥: {Config.GEMINI_API_KEY[:10]}...")
        choice = input("是否要重新设置？(y/N): ").lower()
        if choice != 'y':
            print("保持现有配置")
            return
    
    # 获取API密钥
    print("\n📝 请设置您的Gemini API密钥")
    print("获取地址：https://makersuite.google.com/app/apikey")
    api_key = input("请输入API密钥: ").strip()
    
    if not api_key:
        print("❌ API密钥不能为空")
        return
    
    # 设置API密钥
    Config.set_gemini_api_key(api_key)
    
    # 选择模型
    print("\n🤖 选择使用的模型:")
    print("1. gemini-1.5-flash (快速响应，推荐)")
    print("2. gemini-1.5-pro (更强大)")
    print("3. gemini-pro (经典版本)")
    
    model_choice = input("请选择 (1-3，默认1): ").strip()
    
    model_map = {
        "1": "gemini-1.5-flash",
        "2": "gemini-1.5-pro", 
        "3": "gemini-pro"
    }
    
    selected_model = model_map.get(model_choice, "gemini-1.5-flash")
    Config.GEMINI_MODEL = selected_model
    
    # 设置API类型
    Config.set_current_api("gemini")
    
    print("\n✅ 配置完成！")
    print(f"📝 当前API: {Config.CURRENT_API}")
    print(f"🤖 使用模型: {Config.GEMINI_MODEL}")
    print(f"🔑 API密钥: {Config.GEMINI_API_KEY[:10]}...")
    
    # 测试连接
    print("\n🧪 测试API连接...")
    try:
        from llm_wrapper import get_response_simple
        response = get_response_simple("你好")
        print(f"✅ 连接成功！测试响应: {response[:50]}...")
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        print("请检查API密钥是否正确")

if __name__ == "__main__":
    setup_gemini() 