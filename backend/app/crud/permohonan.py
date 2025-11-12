from sqlmodel import Session, select
from ..models.permohonan import PermohonanInformasi, BerkasDokumen
from typing import List, Optional
from datetime import datetime

def get_permohonan_by_status(session: Session, status: str) -> List[PermohonanInformasi]:
    statement = select(PermohonanInformasi).where(PermohonanInformasi.status_permohonan == status)
    results = session.exec(statement).all()
    return results

def get_permohonan_by_id(session: Session, permohonan_id: int) -> Optional[PermohonanInformasi]:
    return session.get(PermohonanInformasi, permohonan_id)

def update_permohonan_status(session: Session, permohonan_id: int, status: str) -> Optional[PermohonanInformasi]:
    permohonan = session.get(PermohonanInformasi, permohonan_id)
    if permohonan:
        permohonan.status_permohonan = status
        permohonan.updated_at = datetime.utcnow()
        session.add(permohonan)
        session.commit()
        session.refresh(permohonan)
    return permohonan

def create_permohonan_informasi(session: Session, permohonan: PermohonanInformasi) -> PermohonanInformasi:
    session.add(permohonan)
    session.commit()
    session.refresh(permohonan)
    return permohonan

def create_berkas_dokumen(session: Session, berkas: BerkasDokumen) -> BerkasDokumen:
    session.add(berkas)
    session.commit()
    session.refresh(berkas)
    return berkas
