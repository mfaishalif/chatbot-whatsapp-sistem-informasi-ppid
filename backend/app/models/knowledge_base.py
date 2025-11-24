from typing import List, Optional
from datetime import datetime

from sqlmodel import Field, SQLModel, Column
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy import String

class KnowledgeBase(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    content: str
    source_url: Optional[str] = Field(default=None, unique=True, index=True)
    published_date: Optional[datetime] = Field(default=None)
    author: Optional[str] = Field(default=None)
    category: Optional[str] = Field(default=None, index=True)
    tags: List[str] = Field(default_factory=list, sa_column=Column(ARRAY(String)))
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
    is_manual_input: bool = Field(default=False)

    class Config:
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }
