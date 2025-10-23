"""
File: backend/app/models/content_items.py
Deskripsi: Model database untuk item konten (master, teks, gambar, dokumen) dan log scraping.
"""
from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, SQLModel, Relationship
from pgvector.sqlalchemy import Vector
from sqlalchemy import Column

from app.core.config import settings

# Determine vector dimension from settings, default to 1024 if not set
VECTOR_DIM = settings.OLLAMA_EMBEDDING_DIMENSION

class ContentItem(SQLModel, table=True):
    """Tabel master untuk semua konten yang discraping"""
    __tablename__ = "content_items"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    source_url: Optional[str] = Field(default=None, unique=True, index=True)
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    scraper_type: Optional[str] = Field(default=None)  # 'statis', 'dinamis', 'khusus'
    category: Optional[str] = Field(default=None, index=True)
    is_manual_input: bool = Field(default=False)
    
    # Relasi
    text_content: Optional["TextContent"] = Relationship(back_populates="content_item", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    image_contents: list["ImageContent"] = Relationship(back_populates="content_item", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    document_contents: list["DocumentContent"] = Relationship(back_populates="content_item", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    
    def get_rag_text(self, version: str = "default") -> Optional[str]:
        """
        Mendapatkan teks RAG dari konten anak yang sesuai.
        
        Args:
            version: "default", "compact", "simple", atau "metadata_only"
        
        Returns:
            String teks yang dioptimalkan untuk RAG atau None jika tidak ada konten
        """
        # Cek konten teks (one-to-one)
        if self.text_content:
            if version == "compact":
                return self.text_content.rag_text_compact
            return self.text_content.rag_text
        
        # Cek konten gambar (one-to-many, ambil yang pertama)
        if self.image_contents:
            if version == "simple":
                return self.image_contents[0].rag_text_simple
            return self.image_contents[0].rag_text
        
        # Cek konten dokumen (one-to-many, ambil yang pertama)
        if self.document_contents:
            if version == "metadata_only":
                return self.document_contents[0].rag_text_metadata_only
            return self.document_contents[0].rag_text
        
        return None


class TextContent(SQLModel, table=True):
    """Konten berbasis teks (artikel, halaman statis)"""
    __tablename__ = "text_content"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    content_item_id: int = Field(foreign_key="content_items.id", unique=True)
    title: str = Field(index=True)
    content: str
    author: Optional[str] = Field(default=None)
    published_date: Optional[datetime] = Field(default=None)
    tags: Optional[str] = Field(default=None)  # JSON string untuk saat ini, akan menggunakan ARRAY nanti
    formatted_rag_text: Optional[str] = Field(default=None)  # Untuk vektorisasi pgai
    formatted_rag_text: Optional[str] = Field(default=None)  # Untuk vektorisasi pgai
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relasi
    content_item: ContentItem = Relationship(back_populates="text_content")
    
    @property
    def rag_text(self) -> str:
        """
        Membangun teks yang dioptimalkan untuk RAG untuk embedding.
        Format: Judul | Penulis | Konten | Tag
        """
        parts = []
        
        # Judul (selalu ada)
        parts.append(f"Judul: {self.title}")
        
        # Penulis jika tersedia
        if self.author:
            parts.append(f"Penulis: {self.author}")
        
        # Tanggal publikasi untuk konteks temporal
        if self.published_date:
            date_str = self.published_date.strftime("%Y-%m-%d")
            parts.append(f"Tanggal: {date_str}")
        
        # Konten utama
        parts.append(f"Konten: {self.content}")
        
        # Tag untuk klasifikasi topik
        if self.tags:
            parts.append(f"Kategori: {self.tags}")
        
        return "\n".join(parts)
    
    @property
    def rag_text_compact(self) -> str:
        """
        Versi ringkas untuk jendela konteks yang lebih pendek.
        Format: Judul - Konten (500 karakter pertama)
        """
        content_preview = self.content[:500] + "..." if len(self.content) > 500 else self.content
        return f"{self.title} - {content_preview}"


class ImageContent(SQLModel, table=True):
    """Konten gambar dengan deskripsi yang dihasilkan AI"""
    __tablename__ = "image_content"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    content_item_id: int = Field(foreign_key="content_items.id")
    image_url: str
    title: Optional[str] = Field(default=None)
    ai_description: Optional[str] = Field(default=None)
    ocr_text: Optional[str] = Field(default=None)
    image_type: Optional[str] = Field(default=None)  # 'diagram', 'photo', 'document_scan'
    formatted_rag_text: Optional[str] = Field(default=None)  # Untuk vektorisasi pgai
    formatted_rag_text: Optional[str] = Field(default=None)  # Untuk vektorisasi pgai
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relasi
    content_item: ContentItem = Relationship(back_populates="image_contents")
    
    @property
    def rag_text(self) -> str:
        """
        Membangun teks yang dioptimalkan untuk RAG untuk konten gambar.
        Format: [Tipe Gambar] Judul | Deskripsi AI | Teks OCR
        """
        parts = []
        
        # Konteks tipe gambar
        img_type = self.image_type or "gambar"
        parts.append(f"[{img_type.upper()}]")
        
        # Judul jika tersedia
        if self.title:
            parts.append(f"Judul: {self.title}")
        
        # Deskripsi AI (paling penting untuk gambar)
        if self.ai_description:
            parts.append(f"Deskripsi Visual: {self.ai_description}")
        
        # Teks OCR jika tersedia (untuk diagram/dokumen)
        if self.ocr_text:
            parts.append(f"Teks Terbaca: {self.ocr_text}")
        
        # URL Sumber untuk referensi
        parts.append(f"URL: {self.image_url}")
        
        return " | ".join(parts)
    
    @property
    def rag_text_simple(self) -> str:
        """
        Versi sederhana yang berfokus pada konten visual saja.
        """
        if self.ai_description:
            prefix = f"{self.title}: " if self.title else ""
            return f"{prefix}{self.ai_description}"
        return self.title or "Gambar tanpa deskripsi"


class DocumentContent(SQLModel, table=True):
    """Konten dokumen/file (PDF, DOC, dll.)"""
    __tablename__ = "document_content"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    content_item_id: int = Field(foreign_key="content_items.id")
    document_url: str
    title: Optional[str] = Field(default=None)
    document_type: Optional[str] = Field(default=None)  # 'pdf', 'doc', 'xls'
    description: Optional[str] = Field(default=None)
    file_size_bytes: Optional[int] = Field(default=None)
    formatted_rag_text: Optional[str] = Field(default=None)  # Untuk vektorisasi pgai
    formatted_rag_text: Optional[str] = Field(default=None)  # Untuk vektorisasi pgai
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relasi
    content_item: ContentItem = Relationship(back_populates="document_contents")
    
    @property
    def rag_text(self) -> str:
        """
        Membangun teks yang dioptimalkan untuk RAG untuk konten dokumen.
        Format: [Tipe Dokumen] Judul | Deskripsi | URL
        """
        parts = []
        
        # Tipe dokumen
        doc_type = (self.document_type or "file").upper()
        parts.append(f"[DOKUMEN {doc_type}]")
        
        # Judul (penting untuk identifikasi dokumen)
        title = self.title or "Dokumen Tanpa Judul"
        parts.append(f"Judul: {title}")
        
        # Deskripsi/ringkasan
        if self.description:
            parts.append(f"Deskripsi: {self.description}")
        
        # Info file
        if self.file_size_bytes:
            size_mb = self.file_size_bytes / (1024 * 1024)
            parts.append(f"Ukuran: {size_mb:.2f} MB")
        
        # Link download
        parts.append(f"Download: {self.document_url}")
        
        return "\n".join(parts)
    
    @property
    def rag_text_metadata_only(self) -> str:
        """
        Versi tanpa URL (untuk pencarian semantik murni).
        """
        title = self.title or "Dokumen"
        if self.description:
            return f"{title}: {self.description}"
        return title


class ScrapingLog(SQLModel, table=True):
    """Jejak audit untuk operasi scraping"""
    __tablename__ = "scraping_logs"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    target_url: str
    scraper_type: Optional[str] = Field(default=None)
    status: str  # 'success', 'failed', 'partial'
    items_scraped: int = Field(default=0)
    error_message: Optional[str] = Field(default=None)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)
    execution_time_seconds: Optional[float] = Field(default=None)
