from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from app.db.database import get_db
from app.models.knowledge_base import KnowledgeBase
from app.schemas.knowledge_base import KnowledgeBaseResponse
from app.schemas.informasi import InformasiCreate
from app.crud.knowledge_base import create_manual_knowledge_base, update_knowledge_base, delete_knowledge_base


router = APIRouter(tags=["informasi"])

@router.post("/informasi", response_model=KnowledgeBaseResponse, status_code=status.HTTP_201_CREATED)
def create_manual_informasi(
    *,
    session: Session = Depends(get_db),
    informasi_in: InformasiCreate
):
    """Create new informasi/knowledge base item from manual input."""
    kb_item = create_manual_knowledge_base(session=session, item_in=informasi_in)
    return kb_item

@router.get("/informasi", response_model=List[KnowledgeBaseResponse])
def get_all_informasi(session: Session = Depends(get_db)):
    """Get all informasi/knowledge base items"""
    statement = select(KnowledgeBase).order_by(KnowledgeBase.scraped_at.desc())
    results = session.exec(statement).all()
    return results

@router.get("/informasi/{informasi_id}", response_model=KnowledgeBaseResponse)
def get_informasi_by_id(informasi_id: int, session: Session = Depends(get_db)):
    """Get specific informasi by ID"""
    statement = select(KnowledgeBase).where(KnowledgeBase.id == informasi_id)
    result = session.exec(statement).first()
    if not result:
        raise HTTPException(status_code=404, detail="Informasi not found")
    return result

@router.put("/informasi/{informasi_id}", response_model=KnowledgeBaseResponse)
def update_informasi(
    *,
    session: Session = Depends(get_db),
    informasi_id: int,
    informasi_in: InformasiCreate
):
    """Update an informasi/knowledge base item."""
    kb_item = update_knowledge_base(session=session, item_id=informasi_id, item_in=informasi_in)
    if not kb_item:
        raise HTTPException(status_code=404, detail="Informasi not found")
    return kb_item

@router.delete("/informasi/{informasi_id}", response_model=KnowledgeBaseResponse)
def delete_informasi(
    *,
    session: Session = Depends(get_db),
    informasi_id: int
):
    """Delete an informasi/knowledge base item."""
    kb_item = delete_knowledge_base(session=session, item_id=informasi_id)
    if not kb_item:
        raise HTTPException(status_code=404, detail="Informasi not found")
    return kb_item
