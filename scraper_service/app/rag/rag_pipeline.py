"""
File: backend/app/rag/rag_pipeline.py
Deskripsi: Pipeline RAG (Retrieval-Augmented Generation) utama.
"""
from sqlmodel import Session, select
from sqlalchemy import text
from app.models.content_items import ContentItem, TextContent, ImageContent, DocumentContent
from typing import List, Dict, Any, Optional
import os
from ollama import Client
from datetime import datetime

class RAGPipeline:
    def __init__(self, session: Session):
        self.session = session
        self.client = Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
        
        from app.core.config import settings
        self.embedding_model = settings.OLLAMA_EMBEDDING_MODEL
        self.llm_model = settings.OLLAMA_LLM_MODEL

    def search(self, query_text: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Melakukan pencarian semantik menggunakan pgai dan pgvector.
        """
        # Kita mencari di semua tipe konten. 
        # Untuk kesederhanaan, kita akan mencari TextContent terlebih dahulu, tapi idealnya kita harus mencari semua.
        # Mari kita implementasikan pencarian gabungan atau pencarian terpisah.
        
        # Cari TextContent
        text_query = text(f"""
            SELECT 
                tc.id, 
                tc.content_item_id, 
                tc.title, 
                tc.content as text, 
                ci.source_url,
                1 - (tc.embedding <=> ai.ollama_embed(:model, :query, host => :host)) as similarity
            FROM text_content tc
            JOIN content_items ci ON tc.content_item_id = ci.id
            WHERE tc.embedding IS NOT NULL
            ORDER BY similarity DESC
            LIMIT :limit
        """)
        
        # Cari ImageContent
        image_query = text(f"""
            SELECT 
                ic.id, 
                ic.content_item_id, 
                ic.title, 
                ic.ai_description as text, 
                ci.source_url,
                1 - (ic.embedding <=> ai.ollama_embed(:model, :query, host => :host)) as similarity
            FROM image_content ic
            JOIN content_items ci ON ic.content_item_id = ci.id
            WHERE ic.embedding IS NOT NULL
            ORDER BY similarity DESC
            LIMIT :limit
        """)
        
        # Cari DocumentContent
        doc_query = text(f"""
            SELECT 
                dc.id, 
                dc.content_item_id, 
                dc.title, 
                dc.description as text, 
                ci.source_url,
                1 - (dc.embedding <=> ai.ollama_embed(:model, :query, host => :host)) as similarity
            FROM document_content dc
            JOIN content_items ci ON dc.content_item_id = ci.id
            WHERE dc.embedding IS NOT NULL
            ORDER BY similarity DESC
            LIMIT :limit
        """)
        
        # Host untuk pgai (berjalan di dalam container DB) untuk mengakses Ollama
        # Default ke 'http://ollama:11434' yang bekerja untuk komunikasi Docker-ke-Docker
        db_ollama_host = os.getenv("OLLAMA_DB_HOST", "http://host.docker.internal:11434")
        
        params = {"model": self.embedding_model, "query": query_text, "limit": limit, "host": db_ollama_host}
        
        results = []
        
        # Eksekusi query
        text_results = self.session.exec(text_query, params=params).all()
        image_results = self.session.exec(image_query, params=params).all()
        doc_results = self.session.exec(doc_query, params=params).all()
        
        # Gabungkan dan urutkan
        all_results = []
        for r in text_results:
            all_results.append({"type": "text", "title": r.title, "text": r.text, "url": r.source_url, "similarity": r.similarity})
        for r in image_results:
            all_results.append({"type": "image", "title": r.title, "text": r.text, "url": r.source_url, "similarity": r.similarity})
        for r in doc_results:
            all_results.append({"type": "document", "title": r.title, "text": r.text, "url": r.source_url, "similarity": r.similarity})
            
        all_results.sort(key=lambda x: x["similarity"], reverse=True)
        return all_results[:limit]

    def rewrite_query(self, query: str, history_str: str) -> str:
        """
        Menulis ulang pertanyaan pengguna berdasarkan riwayat obrolan agar berdiri sendiri.
        """
        if not history_str:
            return query
            
        system_prompt = """You are a helpful assistant.
        Your task is to rewrite the user's latest question to be a standalone question, based on the chat history.
        - If the question contains references like "itu", "dia", "tersebut", replace them with the actual entities from history.
        - If the question is already standalone, return it exactly as is.
        - Do NOT answer the question. Just rewrite it.
        - Output ONLY the rewritten question."""
        
        user_prompt = f"""Chat History:
        {history_str}
        
        Latest Question: {query}
        
        Rewritten Question:"""
        
        try:
            response = self.client.chat(
                model=self.llm_model,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ]
            )
            rewritten = response['message']['content'].strip()
            print(f"DEBUG: Rewrote '{query}' -> '{rewritten}'")
            return rewritten
        except Exception as e:
            print(f"Error rewriting query: {e}")
            return query

    def generate_answer(self, query: str, context_items: List[Dict[str, Any]]) -> str:
        """
        Menghasilkan jawaban menggunakan LLM dan konteks.
        """
        context_str = "\n\n".join([f"Source: {item['url']}\nTitle: {item['title']}\nContent: {item['text']}" for item in context_items])
        
        system_prompt = """Anda adalah asisten AI untuk PPID (Pejabat Pengelola Informasi dan Dokumentasi) Kabupaten Bojonegoro.
        Jawablah pertanyaan pengguna berdasarkan informasi yang tersedia dalam 'Basis Pengetahuan' di bawah ini.
        
        PENTING:
        - Jangan katakan "berdasarkan sumber yang Anda berikan" atau "konteks yang Anda kirim". Gunakan frasa seperti "Berdasarkan data kami" atau langsung jawab saja.
        - Jika jawaban tidak ditemukan dalam Basis Pengetahuan, katakan bahwa Anda tidak memiliki informasi tersebut dan sarankan untuk menghubungi petugas PPID.
        - Jangan mengarang jawaban."""
        
        user_prompt = f"""Basis Pengetahuan (Internal Knowledge Base):
        {context_str}
        
        Pertanyaan Pengguna: {query}
        """
        
        response = self.client.chat(
            model=self.llm_model,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt}
            ]
        )
        
        return response['message']['content']

    def check_cache(self, query: str, threshold: float = 0.1) -> Optional[str]:
        """
        Memeriksa jika query serupa ada di cache.
        Threshold: Jarak Cosine (lebih rendah lebih mirip). 0.1 sangat ketat, 0.2 longgar.
        """
        # Host untuk pgai (berjalan di dalam container DB) untuk mengakses Ollama
        db_ollama_host = os.getenv("OLLAMA_DB_HOST", "http://host.docker.internal:11434")
        
        cache_query = text(f"""
            SELECT 
                response_text,
                1 - (embedding <=> ai.ollama_embed(:model, :query, host => :host)) as similarity
            FROM semantic_cache
            WHERE embedding IS NOT NULL
            ORDER BY similarity DESC
            LIMIT 1
        """)
        
        params = {"model": self.embedding_model, "query": query, "host": db_ollama_host}
        result = self.session.exec(cache_query, params=params).first()
        
        if result and result.similarity > (1 - threshold):
            print(f"DEBUG: Cache Hit! Similarity: {result.similarity:.4f}")
            return result.response_text
            
        return None

    def save_to_cache(self, query: str, response: str):
        """
        Menyimpan query dan respons ke semantic cache.
        """
        # Host untuk pgai (berjalan di dalam container DB) untuk mengakses Ollama
        db_ollama_host = os.getenv("OLLAMA_DB_HOST", "http://host.docker.internal:11434")
        
        insert_query = text(f"""
            INSERT INTO semantic_cache (query_text, response_text, embedding, created_at)
            VALUES (:query, :response, ai.ollama_embed(:model, :query, host => :host), :created_at)
        """)
        
        params = {
            "model": self.embedding_model, 
            "query": query, 
            "response": response, 
            "host": db_ollama_host,
            "created_at": datetime.utcnow()
        }
        # Debug logging
        with open("/tmp/rag_debug.log", "a") as f:
            f.write(f"[{datetime.utcnow()}] Attempting to save to cache: {query}\n")

        try:
            self.session.exec(insert_query, params=params)
            self.session.commit()
            print("DEBUG: Saved to cache.")
            with open("/tmp/rag_debug.log", "a") as f:
                f.write(f"[{datetime.utcnow()}] SUCCESS: Saved to cache.\n")
        except Exception as e:
            print(f"Error saving to cache: {e}")
            self.session.rollback()
            with open("/tmp/rag_debug.log", "a") as f:
                f.write(f"[{datetime.utcnow()}] ERROR saving to cache: {e}\n")

    def run(self, query: str) -> Dict[str, Any]:
        """
        Menjalankan pipeline RAG lengkap dengan caching.
        """
        # 1. Cek Cache
        cached_answer = self.check_cache(query)
        if cached_answer:
            return {
                "query": query,
                "answer": cached_answer,
                "sources": [], # Cache hit tidak memiliki sumber untuk saat ini
                "cached": True
            }
            
        # 2. Cari & Generate
        results = self.search(query)
        answer = self.generate_answer(query, results)
        
        # 3. Simpan ke Cache
        self.save_to_cache(query, answer)
        
        return {
            "query": query,
            "answer": answer,
            "sources": results,
            "cached": False
        }
