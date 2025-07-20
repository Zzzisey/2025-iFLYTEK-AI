from typing import List, Dict
import os
from dotenv import load_dotenv
from app.services.mock_interview.spark_service import SparkLLMService

load_dotenv()

def get_llm_service():
    """获取LLM服务实例"""
    return SparkLLMService(
        app_id=os.getenv("APP_ID"),
        api_key=os.getenv("API_KEY"),
        api_secret=os.getenv("API_SECRET"),
        domain="lite",
        spark_url="wss://spark-api.xf-yun.com/v1.1/chat"
    )

def get_response_simple(prompt: str) -> str:
    """获取简单的LLM响应"""
    llm_service = get_llm_service()
    question = [{"role": "user", "content": prompt}]
    return llm_service.get_response(question)


def get_response(prompt: str, text_context: List[Dict[str, str]]) -> str:
    """星火API实现"""
    try:
        llm_service = get_llm_service()
        
        text_context.append({"role": "user", "content": prompt})

        # 裁剪历史长度，避免超长
        while sum(len(item["content"]) for item in text_context) > 8000:
            if len(text_context) > 2:
                text_context.pop(1)  # 保留 system
            else:
                break
        
        answer = llm_service.get_response(text_context)
        text_context.append({"role": "assistant", "content": answer})
        return answer
        
    except Exception as e:
        raise Exception(f"星火API调用失败: {str(e)}")
