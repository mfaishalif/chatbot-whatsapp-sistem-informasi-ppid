from sqlmodel import Session, select
from app.models.knowledge_base import KnowledgeBase
from app.schemas.informasi import InformasiCreate
from datetime import datetime
from typing import Optional

def create_or_update_item(item: KnowledgeBase, session: Session) -> KnowledgeBase:
    # This function is for scrapers, which rely on a source_url
    existing_item = session.exec(select(KnowledgeBase).where(KnowledgeBase.source_url == item.source_url)).first()

    if existing_item:
        # Update existing item
        existing_item.title = item.title
        existing_item.content = item.content
        existing_item.published_date = item.published_date
        existing_item.author = item.author
        existing_item.category = item.category
        existing_item.tags = item.tags
        existing_item.scraped_at = datetime.utcnow() # Update scraped_at to now
        existing_item.is_manual_input = item.is_manual_input
        session.add(existing_item)
        session.commit()
        session.refresh(existing_item)
        return existing_item
    else:
        # Create new item
        session.add(item)
        session.commit()
        session.refresh(item)
        return item

def create_manual_knowledge_base(session: Session, item_in: InformasiCreate) -> KnowledgeBase:
    """
    Creates a new knowledge base item from manual input.
    """
    tags_list = [tag.strip() for tag in item_in.tags.split(',')] if item_in.tags else []

    db_item = KnowledgeBase(
        title=item_in.namaInformasi,
        category=item_in.kategori,
        content=item_in.konten,
        author=item_in.penulis,
        published_date=item_in.tanggalTerbit,
        source_url=item_in.sumber,
        tags=tags_list,
        is_manual_input=True
    )
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item

def update_knowledge_base(session: Session, item_id: int, item_in: InformasiCreate) -> Optional[KnowledgeBase]:
    """
    Updates a knowledge base item.
    """
    db_item = session.get(KnowledgeBase, item_id)
    if not db_item:
        return None
    
    tags_list = [tag.strip() for tag in item_in.tags.split(',')] if item_in.tags else []
    
    db_item.title = item_in.namaInformasi
    db_item.category = item_in.kategori
    db_item.content = item_in.konten
    db_item.author = item_in.penulis
    db_item.published_date = item_in.tanggalTerbit
    db_item.source_url = item_in.sumber
    db_item.tags = tags_list
    
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item

def delete_knowledge_base(session: Session, item_id: int) -> Optional[KnowledgeBase]:
    """
    Deletes a knowledge base item.
    """
    db_item = session.get(KnowledgeBase, item_id)
    if not db_item:
        return None
    
    session.delete(db_item)
    session.commit()
    return db_item
