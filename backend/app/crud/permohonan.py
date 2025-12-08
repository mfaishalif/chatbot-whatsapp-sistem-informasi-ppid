"""
File: backend/app/crud/permohonan.py
Deskripsi: Operasi CRUD untuk permohonan informasi dan berkas dokumen.
"""
from sqlmodel import Session, select
from ..models.permohonan import PermohonanInformasi, BerkasDokumen
from typing import List, Optional
from datetime import datetime

def get_permohonan_by_status(session: Session, status: str) -> List[PermohonanInformasi]:
    """Mendapatkan daftar permohonan berdasarkan status."""
    if status == "all":
        statement = select(PermohonanInformasi)
    elif "," in status:
        status_list = status.split(",")
        statement = select(PermohonanInformasi).where(PermohonanInformasi.status_permohonan.in_(status_list))
    else:
        statement = select(PermohonanInformasi).where(PermohonanInformasi.status_permohonan == status)
    results = session.exec(statement).all()
    return results

def get_permohonan_by_id(session: Session, permohonan_id: int) -> Optional[PermohonanInformasi]:
    """Mendapatkan permohonan berdasarkan ID."""
    return session.get(PermohonanInformasi, permohonan_id)

def update_permohonan_status(session: Session, permohonan_id: int, status: str) -> Optional[PermohonanInformasi]:
    """Memperbarui status permohonan."""
    permohonan = session.get(PermohonanInformasi, permohonan_id)
    if permohonan:
        permohonan.status_permohonan = status
        permohonan.updated_at = datetime.utcnow()
        session.add(permohonan)
        session.commit()
        session.refresh(permohonan)
    return permohonan

def create_permohonan_informasi(session: Session, permohonan: PermohonanInformasi) -> PermohonanInformasi:
    """Membuat permohonan informasi baru."""
    session.add(permohonan)
    session.commit()
    session.refresh(permohonan)
    return permohonan

def create_berkas_dokumen(session: Session, berkas: BerkasDokumen) -> BerkasDokumen:
    """Membuat record berkas dokumen baru."""
    session.add(berkas)
    session.commit()
    session.refresh(berkas)
    return berkas
