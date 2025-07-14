import os
from typing import Optional

class Config:
    """配置管理类"""
    
    # Gemini API配置
    GEMINI_API_KEY: Optional[str] = "AIzaSyCWDevA5uv0XeLKePYYOTd9r-_CWxBukgo"
    GEMINI_MODEL: str = "gemini-1.5-flash"  # 可选: gemini-1.5-pro, gemini-1.5-flash, gemini-pro
    
    # 星火API配置（保留作为备选）
    SPARK_APPID: str = "9e5a9b8b"
    SPARK_API_KEY: str = "a3d782ad8d3b84b609505c0caf73c767"
    SPARK_API_SECRET: str = "MzAyMzU3MmM3YTQ3NDkwNDQ2N2M4MDVh"
    SPARK_URL: str = "wss://spark-api.xf-yun.com/v3.5/chat"
    SPARK_DOMAIN: str = "generalv3.5"
    
    # 当前使用的API类型
    CURRENT_API: str = "spark"  # "gemini" 或 "spark"
    
    @classmethod
    def load_from_env(cls):
        """从环境变量加载配置"""
        env_key = os.getenv('GEMINI_API_KEY')
        if env_key:
            cls.GEMINI_API_KEY = env_key

        # 如果环境变量中有API类型设置，则使用它
        api_type = os.getenv('CURRENT_API', None)
        if api_type in ['gemini', 'spark']:
            cls.CURRENT_API = api_type
    
    @classmethod
    def set_gemini_api_key(cls, api_key: str):
        """设置Gemini API密钥"""
        cls.GEMINI_API_KEY = api_key
        os.environ['GEMINI_API_KEY'] = api_key
    
    @classmethod
    def set_current_api(cls, api_type: str):
        """设置当前使用的API类型"""
        if api_type not in ['gemini', 'spark']:
            raise ValueError("API类型必须是 'gemini' 或 'spark'")
        cls.CURRENT_API = api_type
        os.environ['CURRENT_API'] = api_type
    
    @classmethod
    def get_llm_wrapper(cls):
        """根据当前配置返回对应的LLM包装器"""
        if cls.CURRENT_API == "gemini":
            from gemini_llm_wrapper import get_response
            return get_response
        else:
            from spark_llm_wrapper import get_response
            return get_response

# 初始化配置
Config.load_from_env() 