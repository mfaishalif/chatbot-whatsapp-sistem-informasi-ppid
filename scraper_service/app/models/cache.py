"""
File: backend/app/models/cache.py
Deskripsi: Model database untuk Semantic Cache.
"""
from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, SQLModel
from pgvector.sqlalchemy import Vector
from sqlalchemy import Column

class SemanticCache(SQLModel, table=True):
    """
    Cache untuk respons LLM menggunakan kesamaan semantik.
    """
    __tablename__ = "semantic_cache"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    query_text: str = Field(index=True)
    response_text: str
    embedding: Optional[List[float]] = Field(default=None, sa_column=Column(Vector(1024)))
    created_at: datetime = Field(default_factory=datetime.utcnow)
