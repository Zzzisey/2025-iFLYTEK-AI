"""
统一的LLM包装器，支持Gemini和星火API的自动切换
"""
import os
from typing import List, Dict, Optional
from llm_api.config import Config

def get_response(prompt: str, text_context: List[Dict[str, str]], 
                api_key: Optional[str] = None, model: Optional[str] = None) -> str:
    """
    统一的LLM响应接口，根据配置自动选择API
    
    Args:
        prompt: 用户输入的问题
        text_context: 对话历史上下文
        api_key: API密钥（可选）
        model: 模型名称（可选）
    
    Returns:
        str: AI响应内容
    """
    try:
        if Config.CURRENT_API == "gemini":
            return _get_gemini_response(prompt, text_context, api_key, model)
        else:
            return _get_spark_response(prompt, text_context)
    except Exception as e:
        error_msg = f"❌ LLM API调用失败：{str(e)}"
        print(error_msg)
        return error_msg

def _get_gemini_response(prompt: str, text_context: List[Dict[str, str]], 
                        api_key: Optional[str] = None, model: Optional[str] = None) -> str:
    """Gemini API实现"""
    try:
        import google.generativeai as genai
        
        # 使用配置的API密钥或传入的密钥
        api_key = api_key or Config.GEMINI_API_KEY
        if not api_key:
            raise ValueError("请设置GEMINI_API_KEY环境变量或传入api_key参数")
        
        # 配置API
        genai.configure(api_key=api_key)
        
        # 使用配置的模型或传入的模型
        model_name = model or Config.GEMINI_MODEL
        model_instance = genai.GenerativeModel(model_name)
        
        # 构建对话历史
        chat = model_instance.start_chat(history=[])
        
        # 添加历史上下文（跳过system message）
        for message in text_context[1:]:  # 跳过第一个system message
            if message["role"] == "user":
                chat.send_message(message["content"])
            elif message["role"] == "assistant":
                # 对于assistant消息，简化处理
                pass
        
        # 发送当前prompt
        response = chat.send_message(prompt)
        response_text = response.text
        
        # 更新上下文（保持与原有逻辑一致）
        text_context.append({"role": "user", "content": prompt})
        text_context.append({"role": "assistant", "content": response_text})
        
        # 裁剪历史长度，避免超长
        while sum(len(item["content"]) for item in text_context) > 8000:
            if len(text_context) > 2:
                text_context.pop(1)  # 保留 system
            else:
                break
        
        return response_text
        
    except ImportError:
        raise ImportError("请安装google-generativeai: pip install google-generativeai")
    except Exception as e:
        raise Exception(f"Gemini API调用失败: {str(e)}")

def _get_spark_response(prompt: str, text_context: List[Dict[str, str]]) -> str:
    """星火API实现"""
    try:
        import SparkApi
        
        SparkApi.answer = ""
        text_context.append({"role": "user", "content": prompt})

        # 裁剪历史长度，避免超长
        while sum(len(item["content"]) for item in text_context) > 8000:
            if len(text_context) > 2:
                text_context.pop(1)  # 保留 system
            else:
                break

        SparkApi.main(
            appid=Config.SPARK_APPID,
            api_key=Config.SPARK_API_KEY,
            api_secret=Config.SPARK_API_SECRET,
            Spark_url=Config.SPARK_URL,
            domain=Config.SPARK_DOMAIN,
            question=text_context
        )

        text_context.append({"role": "assistant", "content": SparkApi.answer})
        return SparkApi.answer
        
    except ImportError:
        raise ImportError("请确保SparkApi模块可用")
    except Exception as e:
        raise Exception(f"星火API调用失败: {str(e)}")

def get_response_simple(prompt: str, api_key: Optional[str] = None, 
                       model: Optional[str] = None) -> str:
    """
    简化版本，不需要上下文管理
    
    Args:
        prompt: 用户输入的问题
        api_key: API密钥
        model: 模型名称
    
    Returns:
        str: AI响应内容
    """
    if Config.CURRENT_API == "gemini":
        try:
            import google.generativeai as genai
            
            api_key = api_key or Config.GEMINI_API_KEY
            if not api_key:
                raise ValueError("请设置GEMINI_API_KEY环境变量或传入api_key参数")
            
            genai.configure(api_key=api_key)
            model_name = model or Config.GEMINI_MODEL
            model_instance = genai.GenerativeModel(model_name)
            response = model_instance.generate_content(prompt)
            return response.text
            
        except ImportError:
            raise ImportError("请安装google-generativeai: pip install google-generativeai")
        except Exception as e:
            raise Exception(f"Gemini API调用失败: {str(e)}")
    else:
        # 星火API的简化版本
        try:
            import SparkApi
            
            SparkApi.answer = ""
            SparkApi.main(
                appid=Config.SPARK_APPID,
                api_key=Config.SPARK_API_KEY,
                api_secret=Config.SPARK_API_SECRET,
                Spark_url=Config.SPARK_URL,
                domain=Config.SPARK_DOMAIN,
                question=[{"role": "user", "content": prompt}]
            )
            return SparkApi.answer
            
        except ImportError:
            raise ImportError("请确保SparkApi模块可用")
        except Exception as e:
            raise Exception(f"星火API调用失败: {str(e)}")

# 兼容性函数
def get_response_legacy(prompt: str, text_context: List[Dict[str, str]]) -> str:
    """保持与原有接口完全兼容"""
    return get_response(prompt, text_context) 