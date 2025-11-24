from typing import Optional, List
from pydantic import BaseModel
from datetime import date

class InformasiCreate(BaseModel):
    namaInformasi: str
    kategori: str
    konten: str
    penulis: Optional[str] = None
    tanggalTerbit: Optional[date] = None
    sumber: Optional[str] = None
    tags: Optional[str] = None
