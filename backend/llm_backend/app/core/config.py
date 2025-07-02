try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings

from enum import Enum
from pathlib import Path
from typing import Optional

# 获取项目根目录
ROOT_DIR = Path(__file__).parent.parent.parent
ENV_FILE = ROOT_DIR / ".env"

class ServiceType(str, Enum):
    DEEPSEEK = "deepseek"
    OLLAMA = "ollama"

class Settings(BaseSettings):
    # Deepseek settings (可选)
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_BASE_URL: Optional[str] = None
    DEEPSEEK_MODEL: Optional[str] = None
    
    # Vision Model settings (可选)
    VISION_API_KEY: Optional[str] = None
    VISION_BASE_URL: Optional[str] = None
    VISION_MODEL: Optional[str] = None
    
    # Ollama settings (可选)
    OLLAMA_BASE_URL: Optional[str] = None
    OLLAMA_CHAT_MODEL: Optional[str] = None
    OLLAMA_REASON_MODEL: Optional[str] = None
    OLLAMA_EMBEDDING_MODEL: Optional[str] = None
    OLLAMA_AGENT_MODEL: Optional[str] = None
    
    # Service selection (可选)
    CHAT_SERVICE: ServiceType = ServiceType.DEEPSEEK
    REASON_SERVICE: ServiceType = ServiceType.OLLAMA
    AGENT_SERVICE: ServiceType = ServiceType.DEEPSEEK
    
    # Search settings (可选)
    SERPAPI_KEY: Optional[str] = None
    SEARCH_RESULT_COUNT: int = 3
    
    # Database settings (必需)
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "1234"
    DB_NAME: str = "find_job"
    
    # Neo4j settings (可选)
    NEO4J_URL: str = "bolt://localhost:7687"
    NEO4J_USERNAME: str = "neo4j"
    NEO4J_PASSWORD: str = "password"
    NEO4J_DATABASE: str = "neo4j"
    
    # JWT settings (必需)
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis settings (可选)
    REDIS_HOST: Optional[str] = None
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""
    REDIS_CACHE_EXPIRE: int = 3600
    REDIS_CACHE_THRESHOLD: float = 0.8
    
    # Embedding settings (可选)
    EMBEDDING_TYPE: str = "ollama"
    EMBEDDING_MODEL: str = "bge-m3"
    EMBEDDING_THRESHOLD: float = 0.90
    
    # GraphRAG settings (可选)
    GRAPHRAG_PROJECT_DIR: str = "llm_backend/app/graphrag"
    GRAPHRAG_DATA_DIR: str = "data"
    GRAPHRAG_QUERY_TYPE: str = "local"
    GRAPHRAG_RESPONSE_TYPE: str = "text"
    GRAPHRAG_COMMUNITY_LEVEL: int = 3
    GRAPHRAG_DYNAMIC_COMMUNITY: bool = False
    
    @property
    def DATABASE_URL(self) -> str:
        return f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    @property
    def REDIS_URL(self) -> Optional[str]:
        """构建Redis URL"""
        if not self.REDIS_HOST:
            return None
        auth = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"redis://{auth}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    @property
    def NEO4J_CONN_URL(self) -> str:
        """构建Neo4j连接URL"""
        return f"{self.NEO4J_URL}"
    
    class Config:
        env_file = str(ENV_FILE) if ENV_FILE.exists() else None
        env_file_encoding = "utf-8"
        case_sensitive = True

settings = Settings() 