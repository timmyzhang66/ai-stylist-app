"""
应用配置
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用设置"""
    
    # Google AI
    google_api_key: str
    
    # MySQL Database
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str
    mysql_database: str = "ai_stylist"
    
    # Pinecone (Optional)
    pinecone_api_key: Optional[str] = None
    
    # Redis
    redis_url: Optional[str] = None
    
    # External APIs
    openweather_api_key: Optional[str] = None
    serper_api_key: Optional[str] = None
    
    # Application
    environment: str = "development"
    log_level: str = "info"
    port: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# 创建全局配置实例
settings = Settings()
