from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

class KnowledgeBaseResponse(BaseModel):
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
