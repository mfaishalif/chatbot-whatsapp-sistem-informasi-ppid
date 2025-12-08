"""
File: backend/app/rag/text_generator.py
Deskripsi: Layanan untuk menghasilkan teks yang dioptimalkan untuk RAG dari item konten.
"""
from typing import List, Dict, Any, Optional
from sqlmodel import Session, select
from app.models.content_items import ContentItem, TextContent, ImageContent, DocumentContent


class RAGTextGenerator:
    """
    Layanan untuk menghasilkan teks yang dioptimalkan untuk RAG dari item konten.
    Menyediakan akses terpusat ke properti rag_text.
    """
    
    @staticmethod
    def generate_for_content_item(
        content_item: ContentItem, 
        version: str = "default"
    ) -> Optional[str]:
        """
        Menghasilkan teks RAG untuk item konten.
        Mendelegasikan ke tipe konten yang sesuai.
        
        Args:
            content_item: Instance ContentItem
            version: "default", "compact", "simple", atau "metadata_only"
        
        Returns:
            String teks yang dioptimalkan untuk RAG atau None jika tidak ada konten
        """
        return content_item.get_rag_text(version)
    
    @staticmethod
    def generate_batch(
        content_items: List[ContentItem], 
        version: str = "default"
    ) -> List[Dict[str, Any]]:
        """
        Menghasilkan teks RAG untuk beberapa item konten.
        
        Args:
            content_items: List dari instance ContentItem
            version: Versi teks RAG yang akan dihasilkan
        
        Returns:
            List dari dict {id, category, rag_text}
        """
        results = []
        for item in content_items:
            rag_text = item.get_rag_text(version)
            if rag_text:
                results.append({
                    "content_item_id": item.id,
                    "category": item.category,
                    "source_url": item.source_url,
                    "scraper_type": item.scraper_type,
                    "rag_text": rag_text
                })
        return results
    
    @staticmethod
    def generate_for_embedding(
        content_item: ContentItem,
        max_length: int = 2000  # Direkomendasikan untuk bge-m3 (~500 token)
    ) -> str:
        """
        Menghasilkan teks RAG yang dioptimalkan untuk pembuatan embedding.
        Menggunakan versi compact dan memotong jika diperlukan.
        
        Args:
            content_item: Instance ContentItem
            max_length: Panjang karakter maksimum
        
        Returns:
            Teks RAG yang dipotong cocok untuk embedding
        """
        rag_text = content_item.get_rag_text("compact")
        
        if not rag_text:
            return ""
        
        if len(rag_text) > max_length:
            return rag_text[:max_length] + "..."
        
        return rag_text
    
    @staticmethod
    def get_all_rag_texts(session: Session, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Mendapatkan teks RAG untuk semua item konten di database.
        Berguna untuk pembuatan embedding batch.
        
        Args:
            session: Sesi database
            limit: Jumlah item maksimum untuk diambil
        
        Returns:
            List item konten dengan teks RAG mereka
        """
        # Dapatkan semua item konten dengan relasi
        statement = select(ContentItem).limit(limit)
        content_items = session.exec(statement).all()
        
        return RAGTextGenerator.generate_batch(content_items)


# Contoh penggunaan dan pengujian
if __name__ == "__main__":
    from app.db.database import get_db
    
    print("=== RAG Text Generator Test ===\n")
    
    with next(get_db()) as session:
        # Dapatkan beberapa item konten pertama
        generator = RAGTextGenerator()
        
        # Test 1: Pembuatan item tunggal
        content_item = session.exec(select(ContentItem)).first()
        if content_item:
            print("Test 1: Single Item Generation")
            print(f"Item ID: {content_item.id}")
            print(f"Category: {content_item.category}")
            
            # Versi default
            rag_text = generator.generate_for_content_item(content_item)
            print(f"\nDefault RAG Text:\n{rag_text}\n")
            
            # Versi compact
            rag_text_compact = generator.generate_for_content_item(content_item, "compact")
            print(f"Compact RAG Text:\n{rag_text_compact}\n")
            
            # Untuk embedding
            rag_text_embedding = generator.generate_for_embedding(content_item)
            print(f"For Embedding (truncated):\n{rag_text_embedding[:200]}...\n")
        
        # Test 2: Pembuatan batch
        print("\nTest 2: Batch Generation")
        batch_results = generator.get_all_rag_texts(session, limit=5)
        
        for i, result in enumerate(batch_results, 1):
            print(f"\n{i}. Item #{result['content_item_id']}")
            print(f"   Category: {result['category']}")
            print(f"   RAG Text Preview: {result['rag_text'][:100]}...")
        
        print(f"\n✅ Total items processed: {len(batch_results)}")
