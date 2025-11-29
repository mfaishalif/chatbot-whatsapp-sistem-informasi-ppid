from sqlmodel import Session, select
from sqlalchemy import text
from app.models.content_items import ContentItem, TextContent, ImageContent, DocumentContent
from typing import List, Dict, Any, Optional
import os
from ollama import Client

class RAGPipeline:
    def __init__(self, session: Session):
        self.session = session
        self.client = Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
        self.embedding_model = "bge-m3:latest"
        self.llm_model = "llama3.2:latest"

    def search(self, query_text: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Perform semantic search using pgai and pgvector.
        """
        # We search across all content types. 
        # For simplicity, we'll search TextContent first, but ideally we should search all.
        # Let's implement a union search or separate searches.
        
        # Search TextContent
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
        
        # Search ImageContent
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
        
        # Search DocumentContent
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
        
        # Host for pgai (running inside DB container) to access Ollama
        # Default to 'http://ollama:11434' which works for Docker-to-Docker communication
        db_ollama_host = os.getenv("OLLAMA_DB_HOST", "http://ollama:11434")
        
        params = {"model": self.embedding_model, "query": query_text, "limit": limit, "host": db_ollama_host}
        
        results = []
        
        # Execute queries
        text_results = self.session.exec(text_query, params=params).all()
        image_results = self.session.exec(image_query, params=params).all()
        doc_results = self.session.exec(doc_query, params=params).all()
        
        # Combine and sort
        all_results = []
        for r in text_results:
            all_results.append({"type": "text", "title": r.title, "text": r.text, "url": r.source_url, "similarity": r.similarity})
        for r in image_results:
            all_results.append({"type": "image", "title": r.title, "text": r.text, "url": r.source_url, "similarity": r.similarity})
        for r in doc_results:
            all_results.append({"type": "document", "title": r.title, "text": r.text, "url": r.source_url, "similarity": r.similarity})
            
        all_results.sort(key=lambda x: x["similarity"], reverse=True)
        return all_results[:limit]

    def generate_answer(self, query: str, context_items: List[Dict[str, Any]]) -> str:
        """
        Generate answer using LLM and context.
        """
        context_str = "\n\n".join([f"Source: {item['url']}\nTitle: {item['title']}\nContent: {item['text']}" for item in context_items])
        
        system_prompt = """You are a helpful assistant for PPID (Pejabat Pengelola Informasi dan Dokumentasi).
        Use the following context to answer the user's question.
        If the answer is not in the context, say you don't know.
        Keep the answer concise and relevant."""
        
        user_prompt = f"""Context:
        {context_str}
        
        Question: {query}
        """
        
        response = self.client.chat(
            model=self.llm_model,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt}
            ]
        )
        
        return response['message']['content']

    def run(self, query: str) -> Dict[str, Any]:
        """
        Run the full RAG pipeline.
        """
        results = self.search(query)
        answer = self.generate_answer(query, results)
        
        return {
            "query": query,
            "answer": answer,
            "sources": results
        }
