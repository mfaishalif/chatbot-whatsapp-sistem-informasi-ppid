"""
File: backend/app/core/config.py
Deskripsi: Konfigurasi aplikasi menggunakan Pydantic BaseSettings.
"""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Ollama Model Config
    OLLAMA_LLM_MODEL: str = "llama3.2:latest"
    OLLAMA_VISION_MODEL: str = "qwen2.5vl:3b"
    OLLAMA_EMBEDDING_MODEL: str = "bge-m3:latest"
    OLLAMA_EMBEDDING_DIMENSION: int = 1024 # 1024 for bge-m3, 768 for nomic-embed-text
    
    class Config:
        env_file = ".env.local"
        extra = "ignore"


settings = Settings()
