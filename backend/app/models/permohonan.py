"""
File: backend/app/models/permohonan.py
Deskripsi: Model database untuk permohonan informasi dan berkas dokumen.
"""
from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime

class PermohonanInformasi(SQLModel, table=True):
    """Tabel untuk menyimpan data permohonan informasi publik."""
    id_permohonan: Optional[int] = Field(default=None, primary_key=True)
    nama_lengkap: str
    nik: str
    alamat: str
    pekerjaan: str
    no_telpon: str
    email: str
    rincian_informasi: str
    tujuan_penggunaan: str
    cara_memperoleh: str
    cara_mendapatkan_salinan: str
    status_permohonan: str = Field(default="pending")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    berkas: List["BerkasDokumen"] = Relationship(back_populates="permohonan")

class BerkasDokumen(SQLModel, table=True):
    """Tabel untuk menyimpan metadata file yang diunggah (KTP, ToR, dll)."""
    id_berkas: Optional[int] = Field(default=None, primary_key=True)
    id_permohonan: int = Field(foreign_key="permohonaninformasi.id_permohonan")
    jenis_berkas: str
    nama_file_asli: str
    path_file: str
    tipe_mime: str
    ukuran_file: int
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

    permohonan: PermohonanInformasi = Relationship(back_populates="berkas")
