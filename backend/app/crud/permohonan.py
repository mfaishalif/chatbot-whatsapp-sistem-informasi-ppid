from sqlmodel import Session
from ..models.permohonan import PermohonanInformasi, BerkasDokumen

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
