from typing import List, Dict, Any, Optional
from sqlmodel import Session, select
from app.models.content_items import ContentItem, TextContent, ImageContent, DocumentContent


class RAGTextGenerator:
    """
    Service for generating RAG-optimized text from content items.
    Provides centralized access to rag_text properties.
    """
    
    @staticmethod
    def generate_for_content_item(
        content_item: ContentItem, 
        version: str = "default"
    ) -> Optional[str]:
        """
        Generate RAG text for a content item.
        Delegates to appropriate content type.
        
        Args:
            content_item: ContentItem instance
            version: "default", "compact", "simple", or "metadata_only"
        
        Returns:
            RAG-optimized text string or None if no content
        """
        return content_item.get_rag_text(version)
    
    @staticmethod
    def generate_batch(
        content_items: List[ContentItem], 
        version: str = "default"
    ) -> List[Dict[str, Any]]:
        """
        Generate RAG text for multiple content items.
        
        Args:
            content_items: List of ContentItem instances
            version: RAG text version to generate
        
        Returns:
            List of {id, category, rag_text} dicts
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
        max_length: int = 2000  # Recommended for bge-m3 (~500 tokens)
    ) -> str:
        """
        Generate RAG text optimized for embedding generation.
        Uses compact version and truncates if needed.
        
        Args:
            content_item: ContentItem instance
            max_length: Maximum character length
        
        Returns:
            Truncated RAG text suitable for embedding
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
        Get RAG text for all content items in database.
        Useful for batch embedding generation.
        
        Args:
            session: Database session
            limit: Maximum number of items to retrieve
        
        Returns:
            List of content items with their RAG text
        """
        # Get all content items with relationships
        statement = select(ContentItem).limit(limit)
        content_items = session.exec(statement).all()
        
        return RAGTextGenerator.generate_batch(content_items)


# Example usage and testing
if __name__ == "__main__":
    from app.db.database import get_db
    
    print("=== RAG Text Generator Test ===\n")
    
    with next(get_db()) as session:
        # Get first few content items
        generator = RAGTextGenerator()
        
        # Test 1: Single item
        content_item = session.exec(select(ContentItem)).first()
        if content_item:
            print("Test 1: Single Item Generation")
            print(f"Item ID: {content_item.id}")
            print(f"Category: {content_item.category}")
            
            # Default version
            rag_text = generator.generate_for_content_item(content_item)
            print(f"\nDefault RAG Text:\n{rag_text}\n")
            
            # Compact version
            rag_text_compact = generator.generate_for_content_item(content_item, "compact")
            print(f"Compact RAG Text:\n{rag_text_compact}\n")
            
            # For embedding
            rag_text_embedding = generator.generate_for_embedding(content_item)
            print(f"For Embedding (truncated):\n{rag_text_embedding[:200]}...\n")
        
        # Test 2: Batch generation
        print("\nTest 2: Batch Generation")
        batch_results = generator.get_all_rag_texts(session, limit=5)
        
        for i, result in enumerate(batch_results, 1):
            print(f"\n{i}. Item #{result['content_item_id']}")
            print(f"   Category: {result['category']}")
            print(f"   RAG Text Preview: {result['rag_text'][:100]}...")
        
        print(f"\n✅ Total items processed: {len(batch_results)}")
