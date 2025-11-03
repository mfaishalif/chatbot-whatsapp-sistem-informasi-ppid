"""
File: backend/app/crud/content_items.py
Deskripsi: Operasi CRUD untuk item konten (master, teks, gambar, dokumen) dan log scraping.
"""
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
    """Membuat item konten baru (record master)"""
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
    """Mendapatkan item konten yang ada berdasarkan source_url atau membuat yang baru"""
    if source_url:
        existing = session.exec(
            select(ContentItem).where(ContentItem.source_url == source_url)
        ).first()
        if existing:
            existing.updated_at = datetime.utcnow()
            existing.category = category
            existing.scraper_type = scraper_type
            # Haruskah kita memperbarui is_manual_input? Mungkin.
            existing.is_manual_input = is_manual_input
            session.add(existing)
            session.commit()
            session.refresh(existing)
            return existing
    
    return create_content_item(session, source_url, category, scraper_type, is_manual_input)


from sqlalchemy import text

def update_embedding(session: Session, item: Any, model_name: str = "bge-m3:latest"):
    """
    Memperbarui formatted_rag_text dan embedding untuk item konten.
    Menggunakan pgai ai.ollama_embed untuk menghasilkan embedding di database.
    """
    # 1. Generate teks RAG menggunakan properti
    rag_text = item.rag_text
    if not rag_text:
        return

    # 2. Perbarui kolom formatted_rag_text
    item.formatted_rag_text = rag_text
    session.add(item)
    session.commit()
    session.refresh(item)

    # 3. Generate embedding menggunakan pgai
    # Kita menggunakan eksekusi SQL langsung karena SQLModel tidak mendukung pemanggilan fungsi dalam update dengan mudah
    # Catatan: Kita menggunakan http://host.docker.internal:11434 jika berjalan di Docker dan mengakses Ollama lokal
    # Tapi di sini kita mengonfigurasi Ollama di Docker pada port 11434 (jaringan internal)
    # Tunggu, kita mengubah docker-compose untuk menggunakan bind mount dan port 11435:11434
    # Di dalam jaringan Docker, masih http://ollama:11434
    
    # Escape tanda kutip tunggal di rag_text untuk string SQL
    # Sebenarnya, menggunakan parameter lebih aman
    
    table_name = item.__tablename__
    
    
    # Gunakan host dari environment variable atau default ke internal docker network
    import os
    import requests
    db_ollama_host = os.getenv("OLLAMA_DB_HOST", "http://ollama:11434")
    
    # Cek konektivitas ke Ollama sebelum memicu fungsi DB
    # Ini mencegah hanging lama jika Ollama mati/stop
    try:
        # Panggil endpoint version atau tags yang ringan
        # Note: db_ollama_host di sini adalah yang bisa diakses oleh DATABASE container?
        # Salah. db_ollama_host adalah yang dipakai oleh pgai di dalam database.
        # Kita tidak bisa cek konektivitas DB ke Ollama dari sini (API container) dengan mudah 
        # kecuali API container juga punya akses ke Ollama host yang sama.
        # Di docker network, 'ollama' resolve ke IP yang sama.
        # Jadi kita bisa cek dari sini.
        ollama_url = db_ollama_host.replace("http://host.docker.internal", "http://ollama") 
        # Jika db_ollama_host pakai host.docker.internal, di linux container mungkin beda, 
        # tapi asumsi user pakai .env.prod standar 'http://ollama:11434'.
        
        # Simple timeout check (1 second)
        requests.get(f"{ollama_url}/api/version", timeout=1) 
    except Exception:
        print(f"Warning: Ollama tidak dapat dihubungi di {db_ollama_host}. Skipping embedding untuk item {item.id}.")
        return

    query = text(f"""
        UPDATE {table_name}
        SET embedding = ai.ollama_embed(:model, :text, host => :host)
        WHERE id = :id
    """)
    
    try:
        # Gunakan timeout statement level jika didukung, atau andalkan catch global di atas
        # Postgres tidak punya query timeout per statement yang mudah diatur dari sini tanpa session config
        session.exec(query, params={"model": model_name, "text": rag_text, "id": item.id, "host": db_ollama_host})
        session.commit()
    except Exception as e:
        session.rollback() # CRITICAL: Reset aborted transaction so further DB ops don't fail
        print(f"Error menghasilkan embedding untuk {table_name} {item.id}: {e}")
        # Jangan gagalkan seluruh operasi, cukup log error


def create_text_content(
    session: Session,
    content_item: ContentItem,
    title: str,
    content: str,
    author: Optional[str] = None,
    published_date: Optional[datetime] = None,
    tags: Optional[List[str]] = None
) -> TextContent:
    """Membuat atau memperbarui konten teks untuk item konten"""
    # Cek jika konten teks sudah ada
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
    """Membuat konten gambar untuk item konten"""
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
    """Membuat konten dokumen untuk item konten"""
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
    """Mencatat operasi scraping"""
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
    Mem-parsing data JSON Lines dari scraper dan memasukkannya ke dalam skema yang dinormalisasi.
    Mengembalikan jumlah item yang dibuat.
    """
    items_created = 0
    
    for item in scraped_data:
        # Tentukan tipe konten berdasarkan struktur item
        kategori = item.get("kategori", "Unknown")
        # Potong kategori hingga 100 karakter (batas DB)
        if len(kategori) > 100:
            kategori = kategori[:100]
            
        # Ambil source_url
        url_val = item.get("url", item.get("url_gambar", source_url))
        # Pastikan url tidak terlalu panjang (meskipun DB adalah teks, praktik yang baik)
        if url_val and len(url_val) > 2000:
            url_val = url_val[:2000]
        
        # Buat item konten master
        content_item = get_or_create_content_item(
            session=session,
            source_url=url_val,
            category=kategori,
            scraper_type=scraper_type[:50] if scraper_type else None # Potong scraper_type hingga 50
        )
        
        # Deteksi tipe konten dan buat record anak yang sesuai
        if "url_gambar" in item or "deskripsi_ai" in item:
            # Konten gambar
            create_image_content(
                session=session,
                content_item=content_item,
                image_url=item.get("url_gambar", ""),
                title=item.get("judul_gambar", item.get("judul", None)),
                ai_description=item.get("deskripsi_ai", item.get("deskripsi_alur", "")),
                ocr_text=item.get("isi_maklumat", None),
                image_type=item.get("tipe", "photo")
            )
            items_created += 1
            
        elif "document_url" in item or item.get("tipe") == "File PDF" or "File" in item.get("tipe_data", "") or "Dataset" in item.get("tipe_data", ""):
            # Konten dokumen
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
            # Konten teks (default)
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
