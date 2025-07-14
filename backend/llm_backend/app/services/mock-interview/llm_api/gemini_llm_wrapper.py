import google.generativeai as genai
import os
from typing import List, Dict, Any

# 配置Gemini API
def configure_gemini(api_key: str = None):
    """配置Gemini API密钥"""
    if api_key is None:
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("请设置GEMINI_API_KEY环境变量或在调用时传入api_key参数")
    
    genai.configure(api_key=api_key)
    return genai

def get_response(prompt: str, text_context: List[Dict[str, str]], 
                api_key: str = None, model: str = "gemini-1.5-flash") -> str:
    """
    使用Gemini API获取响应，保持与spark_llm_wrapper相同的接口
    
    Args:
        prompt: 用户输入的问题
        text_context: 对话历史上下文
        api_key: Gemini API密钥（可选，优先使用环境变量）
        model: 使用的模型名称
    
    Returns:
        str: AI响应内容
    """
    try:
        # 配置API
        configure_gemini(api_key)
        
        # 创建模型实例
        model_instance = genai.GenerativeModel(model)
        
        # 构建对话历史
        chat = model_instance.start_chat(history=[])
        
        # 添加历史上下文（跳过system message，因为Gemini会自动处理）
        for message in text_context[1:]:  # 跳过第一个system message
            if message["role"] == "user":
                chat.send_message(message["content"])
            elif message["role"] == "assistant":
                # 对于assistant消息，我们需要模拟对话历史
                # 这里简化处理，实际使用时可能需要更复杂的逻辑
                pass
        
        # 发送当前prompt
        response = chat.send_message(prompt)
        
        # 提取响应文本
        response_text = response.text
        
        # 更新上下文（保持与原有逻辑一致）
        text_context.append({"role": "user", "content": prompt})
        text_context.append({"role": "assistant", "content": response_text})
        
        # 裁剪历史长度，避免超长（保持原有逻辑）
        while sum(len(item["content"]) for item in text_context) > 8000:
            if len(text_context) > 2:
                text_context.pop(1)  # 保留 system
            else:
                break
        
        return response_text
        
    except Exception as e:
        error_msg = f"❌ Gemini API调用失败：{str(e)}"
        print(error_msg)
        return error_msg

def get_response_simple(prompt: str, api_key: str = None, model: str = "gemini-1.5-flash") -> str:
    """
    简化版本，不需要上下文管理
    
    Args:
        prompt: 用户输入的问题
        api_key: Gemini API密钥
        model: 使用的模型名称
    
    Returns:
        str: AI响应内容
    """
    try:
        # 配置API
        configure_gemini(api_key)
        
        # 创建模型实例
        model_instance = genai.GenerativeModel(model)
        
        # 直接生成响应
        response = model_instance.generate_content(prompt)
        
        return response.text
        
    except Exception as e:
        error_msg = f"❌ Gemini API调用失败：{str(e)}"
        print(error_msg)
        return error_msg

# 兼容性函数，保持与原有接口一致
def get_response_legacy(prompt: str, text_context: List[Dict[str, str]]) -> str:
    """保持与原有spark_llm_wrapper完全兼容的接口"""
    return get_response(prompt, text_context) 