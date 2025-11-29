from app.chatbot.state import ChatState
from app.rag.rag_pipeline import RAGPipeline
from app.db.database import get_db
from langchain_core.messages import AIMessage

def rag_node(state: ChatState) -> dict:
    """
    Handle RAG (Retrieval-Augmented Generation) queries.
    """
    messages = state['messages']
    last_message = messages[-1]
    query = last_message.content
    
    # Get DB Session
    session_gen = get_db()
    session = next(session_gen)
    
    try:
        pipeline = RAGPipeline(session)
        
        # Search
        results = pipeline.search(query)
        
        # Generate Answer
        answer = pipeline.generate_answer(query, results)
        
        # Append sources to the answer for transparency
        if results:
            answer += "\n\n*Sumber:*"
            seen_urls = set()
            for i, res in enumerate(results, 1):
                url = res.get('url', '')
                if url and url not in seen_urls:
                    answer += f"\n{i}. {res.get('title', 'Dokumen')} ({url})"
                    seen_urls.add(url)
        
        return {
            "messages": [AIMessage(content=answer)],
            "rag_results": results
        }
    except Exception as e:
        print(f"Error in RAG node: {e}")
        return {
            "messages": [AIMessage(content="Maaf, terjadi kesalahan saat mencari informasi. Silakan coba lagi nanti.")]
        }
    finally:
        session.close()
