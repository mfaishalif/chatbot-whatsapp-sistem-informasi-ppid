from sqlmodel import Session, select
from app.db.database import engine
from app.crud.content_items import create_text_content, get_or_create_content_item
from app.models.content_items import ContentItem, TextContent
from app.rag.rag_pipeline import RAGPipeline
import time

def test_integration():
    with Session(engine) as session:
        print("1. Creating dummy content...")
        # Create content item
        item = get_or_create_content_item(
            session=session,
            source_url="http://test.com/pgai-test",
            category="Test",
            scraper_type="manual"
        )
        
        # Create text content (triggers embedding generation)
        text_content = create_text_content(
            session=session,
            content_item=item,
            title="PGAI Test Document",
            content="This is a test document to verify pgai integration with Ollama and TimescaleDB. It contains information about vector databases.",
            tags=["test", "pgai"]
        )
        
        print(f"Created TextContent ID: {text_content.id}")
        
        # Verify embedding
        print("2. Verifying embedding generation...")
        # We need to refresh from DB to see the embedding if it was updated via SQL
        session.refresh(text_content)
        
        # Check if embedding is not None
        # Note: In SQLModel, Vector type might need special handling to check, but let's see if it's populated
        # We can also query directly
        result = session.exec(select(TextContent).where(TextContent.id == text_content.id)).first()
        if result.embedding is not None:
            print("SUCCESS: Embedding generated!")
            # print(f"Embedding preview: {result.embedding[:5]}...")
        else:
            print("FAILURE: Embedding is None!")
            
        # Run RAG Pipeline
        print("3. Running RAG Pipeline search...")
        pipeline = RAGPipeline(session)
        search_results = pipeline.search("vector database")
        
        print(f"Found {len(search_results)} results.")
        for res in search_results:
            print(f"- {res['title']} (Similarity: {res['similarity']:.4f})")
            
        if len(search_results) > 0 and search_results[0]['title'] == "PGAI Test Document":
            print("SUCCESS: Search returned correct result!")
        else:
            print("FAILURE: Search did not return expected result.")

if __name__ == "__main__":
    test_integration()
