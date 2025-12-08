"""
File: backend/app/schemas/informasi.py
Deskripsi: Skema Pydantic untuk validasi data informasi.
"""
from typing import Optional, List
from pydantic import BaseModel
from datetime import date

class InformasiCreate(BaseModel):
    """Skema untuk pembuatan data informasi baru."""
    namaInformasi: str
    kategori: str
    konten: str
    penulis: Optional[str] = None
    tanggalTerbit: Optional[date] = None
    sumber: Optional[str] = None
    tags: Optional[str] = None
