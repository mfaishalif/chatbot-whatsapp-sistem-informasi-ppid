from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List, Any
from app.db.database import get_db
from app.models.content_items import ContentItem, TextContent
from app.schemas.knowledge_base import KnowledgeBaseResponse
from app.schemas.informasi import InformasiCreate
from app.crud.content_items import get_or_create_content_item, create_text_content

router = APIRouter(tags=["informasi"])

def map_content_to_response(item: ContentItem) -> dict:
    # Helper to map ContentItem to KnowledgeBaseResponse format
    response = {
        "id": item.id,
        "source_url": item.source_url,
        "category": item.category,
        "scraped_at": item.scraped_at,
        "is_manual_input": item.is_manual_input,
        "title": "Tanpa Judul",
        "content": "",
        "published_date": None,
        "author": None,
        "tags": []
    }
    
    if item.text_content:
        response["title"] = item.text_content.title
        response["content"] = item.text_content.content
        response["published_date"] = item.text_content.published_date
        response["author"] = item.text_content.author
        if item.text_content.tags:
            # Handle tags string vs list
            response["tags"] = item.text_content.tags.split(",") if isinstance(item.text_content.tags, str) else []
            
    elif item.image_contents:
        img = item.image_contents[0]
        response["title"] = img.title or "Gambar"
        response["content"] = img.ai_description or ""
        
    elif item.document_contents:
        doc = item.document_contents[0]
        response["title"] = doc.title or "Dokumen"
        response["content"] = doc.description or ""
        
    return response

@router.post("/informasi", response_model=KnowledgeBaseResponse, status_code=status.HTTP_201_CREATED)
def create_manual_informasi(
    *,
    session: Session = Depends(get_db),
    informasi_in: InformasiCreate
):
    """Create new informasi/knowledge base item from manual input."""
    try:
        # Create ContentItem
        content_item = get_or_create_content_item(
            session=session,
            source_url=informasi_in.sumber or f"manual-{informasi_in.namaInformasi}", # Fallback if no URL
            category=informasi_in.kategori or "Manual",
            scraper_type="manual",
            is_manual_input=True
        )
        
        # Create TextContent
        tags_list = informasi_in.tags.split(",") if informasi_in.tags else []
        
        # Convert date to datetime if present
        pub_date = None
        if informasi_in.tanggalTerbit:
            from datetime import datetime, time
            pub_date = datetime.combine(informasi_in.tanggalTerbit, time.min)

        create_text_content(
            session=session,
            content_item=content_item,
            title=informasi_in.namaInformasi,
            content=informasi_in.konten,
            author=informasi_in.penulis,
            published_date=pub_date,
            tags=tags_list
        )
        
        return map_content_to_response(content_item)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error creating informasi: {str(e)}")

@router.get("/informasi", response_model=List[KnowledgeBaseResponse])
def get_all_informasi(session: Session = Depends(get_db)):
    """Get all informasi/knowledge base items"""
    # Query ContentItems that have text_content (or all)
    statement = select(ContentItem).order_by(ContentItem.scraped_at.desc())
    results = session.exec(statement).all()
    
    return [map_content_to_response(item) for item in results]

@router.get("/informasi/{informasi_id}", response_model=KnowledgeBaseResponse)
def get_informasi_by_id(informasi_id: int, session: Session = Depends(get_db)):
    """Get specific informasi by ID"""
    item = session.get(ContentItem, informasi_id)
    if not item:
        raise HTTPException(status_code=404, detail="Informasi not found")
    return map_content_to_response(item)

@router.put("/informasi/{informasi_id}", response_model=KnowledgeBaseResponse)
def update_informasi(
    *,
    session: Session = Depends(get_db),
    informasi_id: int,
    informasi_in: InformasiCreate
):
    """Update an informasi/knowledge base item."""
    item = session.get(ContentItem, informasi_id)
    if not item:
        raise HTTPException(status_code=404, detail="Informasi not found")
        
    # Update ContentItem fields
    if informasi_in.sumber:
        item.source_url = informasi_in.sumber
    if informasi_in.kategori:
        item.category = informasi_in.kategori
    session.add(item)
    
    # Update TextContent
    if item.text_content:
        text_content = item.text_content
        text_content.title = informasi_in.namaInformasi
        text_content.content = informasi_in.konten
        text_content.author = informasi_in.penulis
        
        if informasi_in.tanggalTerbit:
            from datetime import datetime, time
            text_content.published_date = datetime.combine(informasi_in.tanggalTerbit, time.min)
        else:
            text_content.published_date = None
            
        if informasi_in.tags:
            text_content.tags = informasi_in.tags # TextContent.tags is str, so this is fine if we want to store raw string
            # But wait, create_text_content joins list.
            # Here we are assigning directly to model field which is str.
            # So passing "api,test" is correct.
        session.add(text_content)
        
        # Trigger embedding update (manual call needed since we are updating directly)
        from app.crud.content_items import update_embedding
        session.commit()
        session.refresh(text_content)
        update_embedding(session, text_content)
    
    session.commit()
    session.refresh(item)
    return map_content_to_response(item)

@router.delete("/informasi/{informasi_id}", response_model=KnowledgeBaseResponse)
def delete_informasi(
    *,
    session: Session = Depends(get_db),
    informasi_id: int
):
    """Delete an informasi/knowledge base item."""
    item = session.get(ContentItem, informasi_id)
    if not item:
        raise HTTPException(status_code=404, detail="Informasi not found")
    
    # Map before deleting to return response
    response = map_content_to_response(item)
    
    session.delete(item)
    session.commit()
    return response
