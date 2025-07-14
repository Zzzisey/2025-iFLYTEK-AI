#!/usr/bin/env python3
"""
与Gemini进行交互式对话
"""

import os
import sys

def chat_with_gemini():
    """与Gemini进行交互式对话"""
    print("🤖 欢迎使用Gemini聊天机器人！")
    print("=" * 50)
    print("输入 'quit' 或 'exit' 退出对话")
    print("输入 'clear' 清空对话历史")
    print("=" * 50)
    
    try:
        from google import genai
        
        # 您的API密钥
        api_key = "AIzaSyCWDevA5uv0XeLKePYYOTd9r-_CWxBukgo"
        
        # 创建客户端
        client = genai.Client(api_key=api_key)
        print("✅ 已连接到Gemini API")
        
        # 对话历史
        conversation_history = []
        
        while True:
            # 获取用户输入
            user_input = input("\n👤 您: ").strip()
            
            # 检查退出命令
            if user_input.lower() in ['quit', 'exit', '退出']:
                print("👋 再见！")
                break
            
            # 检查清空命令
            if user_input.lower() in ['clear', '清空']:
                conversation_history = []
                print("🧹 对话历史已清空")
                continue
            
            # 跳过空输入
            if not user_input:
                continue
            
            try:
                # 构建对话内容
                contents = conversation_history + [user_input]
                print("🤖 Gemini: 正在思考...")
                response = client.models.generate_content(
                    model="gemini-2.0-flash-exp",
                    # model="gemini-2.5-pro",
                    contents=contents
                )
                
                # 显示响应
                print(f"🤖 Gemini: {response.text}")
                
                # 更新对话历史
                conversation_history.append(user_input)
                conversation_history.append(response.text)
                
            except Exception as e:
                print(f"❌ 错误: {e}")
                print("请重试或检查网络连接")
        
    except ImportError:
        print("❌ 请先安装google-genai库:")
        print("pip install google-genai")
    except Exception as e:
        print(f"❌ 连接失败: {e}")

def main():
    """主函数"""
    print("🚀 Gemini 交互式对话")
    print("=" * 50)
    
    chat_with_gemini()

if __name__ == "__main__":
    main()