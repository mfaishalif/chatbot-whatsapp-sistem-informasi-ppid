from sqlmodel import Session, select
from app.models.knowledge_base import KnowledgeBase
from datetime import datetime

def create_or_update_item(item: KnowledgeBase, session: Session) -> KnowledgeBase:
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
