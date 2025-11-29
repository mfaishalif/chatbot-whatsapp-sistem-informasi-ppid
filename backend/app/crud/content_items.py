from sqlmodel import Session, select
from app.models.content_items import ContentItem, TextContent, ImageContent, DocumentContent, ScrapingLog
from datetime import datetime
from typing import Optional, List, Dict, Any


def create_content_item(
    session: Session,
    source_url: Optional[str],
    category: str,
    scraper_type: str,
    is_manual_input: bool = False
) -> ContentItem:
    """Create a new content item (master record)"""
    content_item = ContentItem(
        source_url=source_url,
        category=category,
        scraper_type=scraper_type,
        is_manual_input=is_manual_input
    )
    session.add(content_item)
    session.commit()
    session.refresh(content_item)
    return content_item


def get_or_create_content_item(
    session: Session,
    source_url: Optional[str],
    category: str,
    scraper_type: str,
    is_manual_input: bool = False
) -> ContentItem:
    """Get existing content item by source_url or create new one"""
    if source_url:
        existing = session.exec(
            select(ContentItem).where(ContentItem.source_url == source_url)
        ).first()
        if existing:
            existing.updated_at = datetime.utcnow()
            existing.category = category
            existing.scraper_type = scraper_type
            # Should we update is_manual_input? Maybe.
            existing.is_manual_input = is_manual_input
            session.add(existing)
            session.commit()
            session.refresh(existing)
            return existing
    
    return create_content_item(session, source_url, category, scraper_type, is_manual_input)


from sqlalchemy import text

def update_embedding(session: Session, item: Any, model_name: str = "bge-m3:latest"):
    """
    Update formatted_rag_text and embedding for a content item.
    Uses pgai ai.ollama_embed to generate embedding in the database.
    """
    # 1. Generate RAG text using the property
    rag_text = item.rag_text
    if not rag_text:
        return

    # 2. Update formatted_rag_text column
    item.formatted_rag_text = rag_text
    session.add(item)
    session.commit()
    session.refresh(item)

    # 3. Generate embedding using pgai
    # We use direct SQL execution because SQLModel doesn't support calling functions in update easily
    # Note: We use http://host.docker.internal:11434 if running in Docker and accessing local Ollama
    # But here we configured Ollama in Docker on port 11434 (internal network)
    # Wait, we changed docker-compose to use bind mount and port 11435:11434
    # Inside Docker network, it is still http://ollama:11434
    
    # Escape single quotes in rag_text for SQL string
    # Actually, using parameters is safer
    
    table_name = item.__tablename__
    
    query = text(f"""
        UPDATE {table_name}
        SET embedding = ai.ollama_embed(:model, :text, host => 'http://host.docker.internal:11434')
        WHERE id = :id
    """)
    
    try:
        session.exec(query, params={"model": model_name, "text": rag_text, "id": item.id})
        session.commit()
    except Exception as e:
        print(f"Error generating embedding for {table_name} {item.id}: {e}")
        # Don't fail the whole operation, just log error


def create_text_content(
    session: Session,
    content_item: ContentItem,
    title: str,
    content: str,
    author: Optional[str] = None,
    published_date: Optional[datetime] = None,
    tags: Optional[List[str]] = None
) -> TextContent:
    """Create or update text content for a content item"""
    # Check if text content already exists
    existing = session.exec(
        select(TextContent).where(TextContent.content_item_id == content_item.id)
    ).first()
    
    tags_str = ",".join(tags) if tags else None
    
    if existing:
        existing.title = title
        existing.content = content
        existing.author = author
        existing.published_date = published_date
        existing.tags = tags_str
        session.add(existing)
    else:
        text_content = TextContent(
            content_item_id=content_item.id,
            title=title,
            content=content,
            author=author,
            published_date=published_date,
            tags=tags_str
        )
        session.add(text_content)
        existing = text_content
    
    session.commit()
    session.refresh(existing)
    
    # Generate embedding
    update_embedding(session, existing)
    
    return existing


def create_image_content(
    session: Session,
    content_item: ContentItem,
    image_url: str,
    title: Optional[str] = None,
    ai_description: Optional[str] = None,
    ocr_text: Optional[str] = None,
    image_type: Optional[str] = None
) -> ImageContent:
    """Create image content for a content item"""
    image_content = ImageContent(
        content_item_id=content_item.id,
        image_url=image_url,
        title=title,
        ai_description=ai_description,
        ocr_text=ocr_text,
        image_type=image_type
    )
    session.add(image_content)
    session.commit()
    session.refresh(image_content)
    
    # Generate embedding
    update_embedding(session, image_content)
    
    return image_content


def create_document_content(
    session: Session,
    content_item: ContentItem,
    document_url: str,
    title: Optional[str] = None,
    document_type: Optional[str] = None,
    description: Optional[str] = None,
    file_size_bytes: Optional[int] = None
) -> DocumentContent:
    """Create document content for a content item"""
    document_content = DocumentContent(
        content_item_id=content_item.id,
        document_url=document_url,
        title=title,
        document_type=document_type,
        description=description,
        file_size_bytes=file_size_bytes
    )
    session.add(document_content)
    session.commit()
    session.refresh(document_content)
    
    # Generate embedding
    update_embedding(session, document_content)
    
    return document_content


def log_scraping_operation(
    session: Session,
    target_url: str,
    scraper_type: str,
    status: str,
    items_scraped: int = 0,
    error_message: Optional[str] = None,
    started_at: Optional[datetime] = None,
    completed_at: Optional[datetime] = None
) -> ScrapingLog:
    """Log a scraping operation"""
    if not started_at:
        started_at = datetime.utcnow()
    if not completed_at:
        completed_at = datetime.utcnow()
    
    execution_time = (completed_at - started_at).total_seconds()
    
    log = ScrapingLog(
        target_url=target_url,
        scraper_type=scraper_type,
        status=status,
        items_scraped=items_scraped,
        error_message=error_message,
        started_at=started_at,
        completed_at=completed_at,
        execution_time_seconds=execution_time
    )
    session.add(log)
    session.commit()
    session.refresh(log)
    return log


def parse_scraper_json_to_db(session: Session, scraped_data: List[Dict[str, Any]], source_url: str, scraper_type: str) -> int:
    """
    Parse JSON Lines data from scrapers and insert into normalized schema.
    Returns number of items created.
    """
    items_created = 0
    
    for item in scraped_data:
        # Determine content type based on item structure
        kategori = item.get("kategori", "Unknown")
        # Truncate category to 100 chars (DB limit)
        if len(kategori) > 100:
            kategori = kategori[:100]
            
        # Get source_url
        url_val = item.get("url", item.get("url_gambar", source_url))
        # Ensure url is not too long (though DB is text, good practice)
        if url_val and len(url_val) > 2000:
            url_val = url_val[:2000]
        
        # Create master content item
        content_item = get_or_create_content_item(
            session=session,
            source_url=url_val,
            category=kategori,
            scraper_type=scraper_type[:50] if scraper_type else None # Truncate scraper_type to 50
        )
        
        # Detect content type and create appropriate child record
        if "url_gambar" in item or "deskripsi_ai" in item:
            # Image content
            create_image_content(
                session=session,
                content_item=content_item,
                image_url=item.get("url_gambar", ""),
                title=item.get("judul_gambar", item.get("judul", None)),
                ai_description=item.get("deskripsi_ai", ""),
                ocr_text=item.get("isi_maklumat", None),
                image_type=item.get("tipe", "photo")
            )
            items_created += 1
            
        elif "document_url" in item or item.get("tipe") == "File PDF" or "File" in item.get("tipe_data", "") or "Dataset" in item.get("tipe_data", ""):
            # Document content
            create_document_content(
                session=session,
                content_item=content_item,
                document_url=item.get("url", ""),
                title=item.get("judul", ""),
                document_type="pdf",
                description=item.get("rag_text", "")
            )
            items_created += 1
            
        else:
            # Text content (default)
            create_text_content(
                session=session,
                content_item=content_item,
                title=item.get("judul", item.get("title", "Untitled")),
                content=item.get("konten", item.get("rag_text", "")),
                author=item.get("penulis", None),
                published_date=None,
                tags=item.get("tags", [])
            )
            items_created += 1
    
    return items_created
