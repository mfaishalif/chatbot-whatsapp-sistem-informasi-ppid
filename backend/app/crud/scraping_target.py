"""
File: backend/app/crud/scraping_target.py
Deskripsi: Operasi CRUD untuk target scraping.
"""
from sqlmodel import Session, select
from typing import List, Optional
from ..models.scraping import ScrapingTarget

def get_all_scraping_targets(session: Session) -> List[ScrapingTarget]:
    """Mendapatkan semua target scraping."""
    return session.exec(select(ScrapingTarget)).all()

def get_scraping_target_by_id(session: Session, target_id: int) -> Optional[ScrapingTarget]:
    """Mendapatkan target scraping berdasarkan ID."""
    return session.get(ScrapingTarget, target_id)

def create_scraping_target(session: Session, url: str, type: str) -> ScrapingTarget:
    """Membuat target scraping baru."""
    db_target = ScrapingTarget(url=url, type=type)
    session.add(db_target)
    session.commit()
    session.refresh(db_target)
    return db_target

def update_scraping_target(session: Session, target_id: int, url: str, type: str) -> Optional[ScrapingTarget]:
    """Memperbarui target scraping yang ada."""
    db_target = session.get(ScrapingTarget, target_id)
    if db_target:
        db_target.url = url
        db_target.type = type
        session.add(db_target)
        session.commit()
        session.refresh(db_target)
    return db_target

def delete_scraping_target(session: Session, target_id: int) -> Optional[ScrapingTarget]:
    """Menghapus target scraping."""
    db_target = session.get(ScrapingTarget, target_id)
    if db_target:
        session.delete(db_target)
        session.commit()
    return db_target
