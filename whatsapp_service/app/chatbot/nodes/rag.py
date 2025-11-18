"""
File: backend/app/chatbot/nodes/rag.py
Deskripsi: Node untuk menangani pertanyaan informasi menggunakan RAG (Retrieval-Augmented Generation).
"""
from app.chatbot.state import ChatState
from app.rag.rag_pipeline import RAGPipeline
from app.db.database import get_db
from langchain_core.messages import AIMessage

def rag_node(state: ChatState) -> dict:
    """
    Menangani query RAG (Retrieval-Augmented Generation).
    """
    messages = state['messages']
    last_message = messages[-1]
    query = last_message.content
    
    # Ambil Sesi DB
    session_gen = get_db()
    session = next(session_gen)
    
    try:
        pipeline = RAGPipeline(session)
        
        # 1. Penulisan Ulang Query Kontekstual (Contextual Query Rewriting)
        # Ambil 5 pesan terakhir untuk konteks
        history_msgs = messages[-5:-1] # Kecualikan pesan saat ini
        history_str = "\n".join([f"{'User' if m.type == 'human' else 'Bot'}: {m.content}" for m in history_msgs])
        
        rewritten_query = pipeline.rewrite_query(query, history_str)
        
        # Cari menggunakan query yang sudah ditulis ulang
        results = pipeline.search(rewritten_query)
        
        # Generate Jawaban
        answer = pipeline.generate_answer(query, results)
        
        # Tambahkan sumber ke jawaban untuk transparansi, HANYA jika jawaban berguna
        # Heuristik: Jika jawaban mengandung "tidak ada konteks" atau "tidak tahu", jangan tampilkan sumber
        negative_phrases = [
            "tidak ada konteks", 
            "tidak tahu", 
            "maaf, saya tidak bisa", 
            "tidak menemukan informasi",
            "tidak ada informasi",
            "tidak ditemukan",
            "mohon maaf"
        ]
        is_negative_answer = any(phrase in answer.lower() for phrase in negative_phrases)
        
        if results and not is_negative_answer:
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
        print(f"Error di node RAG: {e}")
        return {
            "messages": [AIMessage(content="Maaf, terjadi kesalahan saat mencari informasi. Silakan coba lagi nanti.")]
        }
    finally:
        session.close()
