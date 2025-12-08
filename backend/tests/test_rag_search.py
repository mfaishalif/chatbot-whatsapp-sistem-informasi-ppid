from app.db.database import get_db
from app.rag.rag_pipeline import RAGPipeline

def test_rag_search():
    query = "berikan aku video profil bojonegoro kabupaten"
    print(f"Testing RAG Search for query: '{query}'")
    
    session_gen = get_db()
    session = next(session_gen)
    
    try:
        pipeline = RAGPipeline(session)
        results = pipeline.search(query, limit=5)
        
        print(f"\nFound {len(results)} results:")
        for i, res in enumerate(results):
            print(f"\n[{i+1}] Similarity: {res['similarity']:.4f}")
            print(f"Title: {res['title']}")
            print(f"Source: {res['url']}")
            print(f"Content Preview: {res['text'][:200]}...")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    test_rag_search()
