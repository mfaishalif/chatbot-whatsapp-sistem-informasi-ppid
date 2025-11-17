"""
File: backend/app/schemas/informasi.py
Deskripsi: Skema Pydantic untuk respons informasi/konten.
"""
from typing import List, Optional
from datetime import datetime, date
from pydantic import BaseModel


class InformasiCreate(BaseModel):
    """Skema untuk membuat/memperbarui informasi manual."""
    namaInformasi: str
    konten: str
    kategori: Optional[str] = None
    sumber: Optional[str] = None
    penulis: Optional[str] = None
    tanggalTerbit: Optional[date] = None
    tags: Optional[str] = None


class InformasiResponse(BaseModel):
    """Skema untuk respons item informasi."""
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


class PaginatedInformasiResponse(BaseModel):
    """Skema untuk respons informasi yang dipaginasi."""
    items: List[InformasiResponse]
    total: int
