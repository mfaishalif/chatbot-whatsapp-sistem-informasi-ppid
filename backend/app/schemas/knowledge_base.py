"""
File: backend/app/schemas/knowledge_base.py
Deskripsi: Skema Pydantic untuk respons basis pengetahuan.
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

class KnowledgeBaseResponse(BaseModel):
    """Skema untuk respons item basis pengetahuan."""
    id: int
    title: str
    content: str
    source_url: str
    published_date: Optional[datetime]
    author: Optional[str]
    category: Optional[str]
    tags: List[str]
    scraped_at: datetime
    is_manual_input: bool

    class Config:
        from_attributes = True

class PaginatedKnowledgeBaseResponse(BaseModel):
    """Skema untuk respons basis pengetahuan yang dipaginasi."""
    items: List[KnowledgeBaseResponse]
    total: int
