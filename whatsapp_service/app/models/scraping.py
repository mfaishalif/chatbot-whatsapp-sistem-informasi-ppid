"""
File: backend/app/models/scraping.py
Deskripsi: Model database untuk target scraping.
"""
from typing import Optional
from sqlmodel import SQLModel, Field

class ScrapingTarget(SQLModel, table=True):
    """Tabel untuk menyimpan URL target scraping."""
    id: Optional[int] = Field(default=None, primary_key=True)
    url: str = Field(index=True, unique=True)
    type: str # "statis", "dinamis", atau "khusus"
