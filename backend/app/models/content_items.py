from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, SQLModel, Relationship
from pgvector.sqlalchemy import Vector
from sqlalchemy import Column

class ContentItem(SQLModel, table=True):
    """Master table for all scraped content"""
    __tablename__ = "content_items"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    source_url: Optional[str] = Field(default=None, unique=True, index=True)
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    scraper_type: Optional[str] = Field(default=None)  # 'statis', 'dinamis', 'khusus'
    category: Optional[str] = Field(default=None, index=True)
    is_manual_input: bool = Field(default=False)
    
    # Relationships
    text_content: Optional["TextContent"] = Relationship(back_populates="content_item", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    image_contents: list["ImageContent"] = Relationship(back_populates="content_item", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    document_contents: list["DocumentContent"] = Relationship(back_populates="content_item", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    
    def get_rag_text(self, version: str = "default") -> Optional[str]:
        """
        Get RAG text from appropriate child content.
        
        Args:
            version: "default", "compact", "simple", or "metadata_only"
        
        Returns:
            RAG-optimized text string or None if no content
        """
        # Check text content (one-to-one)
        if self.text_content:
            if version == "compact":
                return self.text_content.rag_text_compact
            return self.text_content.rag_text
        
        # Check image contents (one-to-many, get first)
        if self.image_contents:
            if version == "simple":
                return self.image_contents[0].rag_text_simple
            return self.image_contents[0].rag_text
        
        # Check document contents (one-to-many, get first)
        if self.document_contents:
            if version == "metadata_only":
                return self.document_contents[0].rag_text_metadata_only
            return self.document_contents[0].rag_text
        
        return None


class TextContent(SQLModel, table=True):
    """Text-based content (articles, static pages)"""
    __tablename__ = "text_content"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    content_item_id: int = Field(foreign_key="content_items.id", unique=True)
    title: str = Field(index=True)
    content: str
    author: Optional[str] = Field(default=None)
    published_date: Optional[datetime] = Field(default=None)
    tags: Optional[str] = Field(default=None)  # JSON string for now, will use ARRAY later
    formatted_rag_text: Optional[str] = Field(default=None)  # For pgai vectorization
    embedding: Optional[List[float]] = Field(default=None, sa_column=Column(Vector(1024)))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationship
    content_item: ContentItem = Relationship(back_populates="text_content")
    
    @property
    def rag_text(self) -> str:
        """
        Construct RAG-optimized text for embedding.
        Format: Title | Author | Content | Tags
        """
        parts = []
        
        # Title (always present)
        parts.append(f"Judul: {self.title}")
        
        # Author if available
        if self.author:
            parts.append(f"Penulis: {self.author}")
        
        # Published date for temporal context
        if self.published_date:
            date_str = self.published_date.strftime("%Y-%m-%d")
            parts.append(f"Tanggal: {date_str}")
        
        # Main content
        parts.append(f"Konten: {self.content}")
        
        # Tags for topic classification
        if self.tags:
            parts.append(f"Kategori: {self.tags}")
        
        return "\n".join(parts)
    
    @property
    def rag_text_compact(self) -> str:
        """
        Compact version for shorter context windows.
        Format: Title - Content (first 500 chars)
        """
        content_preview = self.content[:500] + "..." if len(self.content) > 500 else self.content
        return f"{self.title} - {content_preview}"


class ImageContent(SQLModel, table=True):
    """Image content with AI-generated descriptions"""
    __tablename__ = "image_content"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    content_item_id: int = Field(foreign_key="content_items.id")
    image_url: str
    title: Optional[str] = Field(default=None)
    ai_description: Optional[str] = Field(default=None)
    ocr_text: Optional[str] = Field(default=None)
    image_type: Optional[str] = Field(default=None)  # 'diagram', 'photo', 'document_scan'
    formatted_rag_text: Optional[str] = Field(default=None)  # For pgai vectorization
    embedding: Optional[List[float]] = Field(default=None, sa_column=Column(Vector(1024)))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationship
    content_item: ContentItem = Relationship(back_populates="image_contents")
    
    @property
    def rag_text(self) -> str:
        """
        Construct RAG-optimized text for image content.
        Format: [Image Type] Title | AI Description | OCR Text
        """
        parts = []
        
        # Image type context
        img_type = self.image_type or "gambar"
        parts.append(f"[{img_type.upper()}]")
        
        # Title if available
        if self.title:
            parts.append(f"Judul: {self.title}")
        
        # AI Description (most important for images)
        if self.ai_description:
            parts.append(f"Deskripsi Visual: {self.ai_description}")
        
        # OCR text if available (for diagrams/documents)
        if self.ocr_text:
            parts.append(f"Teks Terbaca: {self.ocr_text}")
        
        # Source URL for reference
        parts.append(f"URL: {self.image_url}")
        
        return " | ".join(parts)
    
    @property
    def rag_text_simple(self) -> str:
        """
        Simple version focusing on visual content only.
        """
        if self.ai_description:
            prefix = f"{self.title}: " if self.title else ""
            return f"{prefix}{self.ai_description}"
        return self.title or "Gambar tanpa deskripsi"


class DocumentContent(SQLModel, table=True):
    """Document/file content (PDFs, DOCs, etc.)"""
    __tablename__ = "document_content"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    content_item_id: int = Field(foreign_key="content_items.id")
    document_url: str
    title: Optional[str] = Field(default=None)
    document_type: Optional[str] = Field(default=None)  # 'pdf', 'doc', 'xls'
    description: Optional[str] = Field(default=None)
    file_size_bytes: Optional[int] = Field(default=None)
    formatted_rag_text: Optional[str] = Field(default=None)  # For pgai vectorization
    embedding: Optional[List[float]] = Field(default=None, sa_column=Column(Vector(1024)))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationship
    content_item: ContentItem = Relationship(back_populates="document_contents")
    
    @property
    def rag_text(self) -> str:
        """
        Construct RAG-optimized text for document content.
        Format: [Document Type] Title | Description | URL
        """
        parts = []
        
        # Document type
        doc_type = (self.document_type or "file").upper()
        parts.append(f"[DOKUMEN {doc_type}]")
        
        # Title (important for document identification)
        title = self.title or "Dokumen Tanpa Judul"
        parts.append(f"Judul: {title}")
        
        # Description/summary
        if self.description:
            parts.append(f"Deskripsi: {self.description}")
        
        # File info
        if self.file_size_bytes:
            size_mb = self.file_size_bytes / (1024 * 1024)
            parts.append(f"Ukuran: {size_mb:.2f} MB")
        
        # Download link
        parts.append(f"Download: {self.document_url}")
        
        return "\n".join(parts)
    
    @property
    def rag_text_metadata_only(self) -> str:
        """
        Version without URL (for pure semantic search).
        """
        title = self.title or "Dokumen"
        if self.description:
            return f"{title}: {self.description}"
        return title


class ScrapingLog(SQLModel, table=True):
    """Audit trail for scraping operations"""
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
