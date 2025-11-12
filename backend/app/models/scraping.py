from typing import Optional
from sqlmodel import SQLModel, Field

class ScrapingTarget(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    url: str = Field(index=True, unique=True)
    type: str # "statis" or "dinamis"
