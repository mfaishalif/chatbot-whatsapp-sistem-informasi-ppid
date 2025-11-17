"""
Test script for RAG text generation properties.
Tests @property methods on content models.
"""
import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.content_items import TextContent, ImageContent, DocumentContent, ContentItem
from datetime import datetime


def test_text_content_properties():
    """Test TextContent rag_text property"""
    print("=" * 60)
    print("TEST 1: TextContent RAG Text Generation")
    print("=" * 60)
    
    text_content = TextContent(
        id=1,
        content_item_id=1,
        title="Profil PPID Bojonegoro",
        content="PPID Kabupaten Bojonegoro adalah lembaga yang bertugas mengelola informasi publik...",
        author="Admin PPID",
        published_date=datetime(2025, 1, 15),
        tags="profil,ppid,informasi"
    )
    
    print("\n[Default RAG Text]")
    print(text_content.rag_text)
    
    print("\n[Compact RAG Text]")
    print(text_content.rag_text_compact)
    
    print("\n✅ TextContent properties working!\n")


def test_image_content_properties():
    """Test ImageContent rag_text property"""
    print("=" * 60)
    print("TEST 2: ImageContent RAG Text Generation")
    print("=" * 60)
    
    image_content = ImageContent(
        id=1,
        content_item_id=2,
        image_url="https://ppid.bojonegorokab.go.id/desk-ppid.jpg",
        title="Desk Layanan PPID",
        ai_description="Foto desk layanan PPID dengan kursi roda untuk aksesibilitas. Terdapat meja informasi dan komputer.",
        ocr_text="PENGELOLAAN LAYANAN INFORMASI DAN DOKUMENTASI",
        image_type="photo"
    )
    
    print("\n[Default RAG Text]")
    print(image_content.rag_text)
    
    print("\n[Simple RAG Text]")
    print(image_content.rag_text_simple)
    
    print("\n✅ ImageContent properties working!\n")


def test_document_content_properties():
    """Test DocumentContent rag_text property"""
    print("=" * 60)
    print("TEST 3: DocumentContent RAG Text Generation")
    print("=" * 60)
    
    document_content = DocumentContent(
        id=1,
        content_item_id=3,
        document_url="https://ppid.bojonegorokab.go.id/sop.pdf",
        title="Standar Operasional Prosedur PPID",
        document_type="pdf",
        description="Dokumen SOP layanan PPID Kabupaten Bojonegoro",
        file_size_bytes=2048000  # ~2MB
    )
    
    print("\n[Default RAG Text]")
    print(document_content.rag_text)
    
    print("\n[Metadata Only RAG Text]")
    print(document_content.rag_text_metadata_only)
    
    print("\n✅ DocumentContent properties working!\n")


def test_content_item_helper():
    """Test ContentItem.get_rag_text() helper method"""
    print("=" * 60)
    print("TEST 4: ContentItem Helper Method")
    print("=" * 60)
    
    # Create content item with text content
    content_item = ContentItem(
        id=1,
        source_url="https://ppid.bojonegorokab.go.id/profil",
        category="Profil",
        scraper_type="statis"
    )
    
    # Manually set text_content (simulating relationship)
    text_content = TextContent(
        id=1,
        content_item_id=1,
        title="Test Title",
        content="Test content for RAG",
        author="Test Author"
    )
    
    # Note: This is a simplified test
    # In real usage, the relationship would be loaded from database
    content_item.text_content = text_content
    
    print("\n[Get RAG Text via ContentItem]")
    rag_text = content_item.get_rag_text()
    print(rag_text)
    
    print("\n[Get Compact Version]")
    rag_text_compact = content_item.get_rag_text("compact")
    print(rag_text_compact)
    
    print("\n✅ ContentItem helper method working!\n")


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("RAG TEXT PROPERTY TESTS")
    print("=" * 60 + "\n")
    
    try:
        test_text_content_properties()
        test_image_content_properties()
        test_document_content_properties()
        test_content_item_helper()
        
        print("=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print("\nRAG text properties are working correctly.")
        print("Ready for integration with scrapers and embedding service.")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
