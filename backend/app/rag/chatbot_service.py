"""
File: backend/app/rag/chatbot_service.py
Deskripsi: Layanan chatbot wrapper untuk RAG pipeline.
"""
from app.rag.rag_pipeline import RAGPipeline
from app.db.database import get_db
from sqlmodel import Session

class ChatbotService:
    def process_message(self, message: str) -> str:
        """
        Memproses pesan pengguna menggunakan RAG pipeline.
        
        Args:
            message: Pesan teks dari pengguna
            
        Returns:
            Jawaban dari chatbot
        """
        # Buat sesi baru untuk setiap permintaan
        # Dalam aplikasi nyata, kita harus menangani siklus hidup sesi dengan lebih baik (misalnya injeksi dependensi)
        # Untuk saat ini, kita akan membuat generator dan mendapatkan sesi
        session_gen = get_db()
        session = next(session_gen)
        
        try:
            pipeline = RAGPipeline(session)
            result = pipeline.run(message)
            return result["answer"]
        finally:
            session.close()

cbot_service = ChatbotService()
