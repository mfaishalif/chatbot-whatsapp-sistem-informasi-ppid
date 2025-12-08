"""
File: backend/app/api/informasi.py
Deskripsi: Endpoint untuk mengelola Informasi/Knowledge Base (CRUD).
"""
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
    """
    Helper untuk memetakan ContentItem ke format KnowledgeBaseResponse.
    """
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
    """
    Membuat item informasi/knowledge base baru dari input manual.
    """
    try:
        # Buat ContentItem
        content_item = get_or_create_content_item(
            session=session,
            source_url=informasi_in.sumber or f"manual-{informasi_in.namaInformasi}", # Fallback jika tidak ada URL
            category=informasi_in.kategori or "Manual",
            scraper_type="manual",
            is_manual_input=True
        )
        
        # Buat TextContent
        tags_list = informasi_in.tags.split(",") if informasi_in.tags else []
        
        # Konversi date ke datetime jika ada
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
        raise HTTPException(status_code=500, detail=f"Gagal membuat informasi: {str(e)}")

from app.schemas.knowledge_base import KnowledgeBaseResponse, PaginatedKnowledgeBaseResponse
from sqlmodel import func

# ... imports ...

@router.get("/informasi", response_model=PaginatedKnowledgeBaseResponse)
def get_all_informasi(
    session: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 10
):
    """
    Mendapatkan semua item informasi/knowledge base dengan pagination.
    """
    # Hitung total item
    count_statement = select(func.count(ContentItem.id))
    total = session.exec(count_statement).one()

    # Query item dengan pagination
    statement = select(ContentItem).order_by(ContentItem.scraped_at.desc()).offset(skip).limit(limit)
    results = session.exec(statement).all()
    
    items = [map_content_to_response(item) for item in results]
    
    return PaginatedKnowledgeBaseResponse(items=items, total=total)

@router.get("/informasi/{informasi_id}", response_model=KnowledgeBaseResponse)
def get_informasi_by_id(informasi_id: int, session: Session = Depends(get_db)):
    """
    Mendapatkan informasi spesifik berdasarkan ID.
    """
    item = session.get(ContentItem, informasi_id)
    if not item:
        raise HTTPException(status_code=404, detail="Informasi tidak ditemukan")
    return map_content_to_response(item)

@router.put("/informasi/{informasi_id}", response_model=KnowledgeBaseResponse)
def update_informasi(
    *,
    session: Session = Depends(get_db),
    informasi_id: int,
    informasi_in: InformasiCreate
):
    """
    Memperbarui item informasi/knowledge base.
    """
    item = session.get(ContentItem, informasi_id)
    if not item:
        raise HTTPException(status_code=404, detail="Informasi tidak ditemukan")
        
    # Update field ContentItem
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
            text_content.tags = informasi_in.tags # TextContent.tags adalah str
            # create_text_content menggabungkan list.
            # Di sini kita assign langsung ke field model yang berupa str.
            # Jadi passing "api,test" sudah benar.
        session.add(text_content)
        
        # Trigger update embedding (panggil manual karena update langsung)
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
    """
    Menghapus item informasi/knowledge base.
    """
    item = session.get(ContentItem, informasi_id)
    if not item:
        raise HTTPException(status_code=404, detail="Informasi tidak ditemukan")
    
    # Map sebelum menghapus untuk return response
    response = map_content_to_response(item)
    
    session.delete(item)
    session.commit()
    return response
