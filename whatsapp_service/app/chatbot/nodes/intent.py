"""
File: backend/app/chatbot/nodes/intent.py
Deskripsi: Node untuk klasifikasi intent pengguna (Fast Path + LLM Fallback).
"""
import os
from langchain_ollama import ChatOllama
from app.chatbot.state import ChatState
from app.chatbot.prompts import INTENT_PROMPT
from app.chatbot.nodes.fast_path import keyword_classifier

def intent_classifier(state: ChatState) -> dict:
    """
    Mengklasifikasikan intent pengguna berdasarkan pesan terakhir.
    Menggunakan Fast Path (Keyword) terlebih dahulu, kemudian fallback ke LLM.
    """
    messages = state['messages']
    if not messages:
        return {"intent": "ambigu"}
        
    last_message = messages[-1]
    content = last_message.content if hasattr(last_message, 'content') else str(last_message)
    
    # Cek sesi registrasi aktif
    if state.get("registration_data"):
        return {"intent": "registration_active"}
        
    # --- FAST PATH (Fase 1) ---
    fast_result = keyword_classifier(state)
    if fast_result["intent"]:
        print(f"DEBUG: Fast Path Hit -> {fast_result['intent']}")
        return fast_result
    
    # --- SLOW PATH (LLM) ---
    # Inisialisasi LLM
    # Gunakan localhost sebagai default untuk testing lokal, bisa di-override via env var
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    
    from app.core.config import settings
    
    llm = ChatOllama(
        model=settings.OLLAMA_LLM_MODEL,
        base_url=ollama_host,
        temperature=0
    )
    
    chain = INTENT_PROMPT | llm
    
    try:
        response = chain.invoke({"message": content})
        intent = response.content.strip().lower()
        
        # Bersihkan string intent (hapus tanda baca jika ada)
        intent = intent.replace('"', '').replace("'", "").replace(".", "").replace("`", "")
        
        # Validasi intent
        valid_intents = [
            "basa_basi", "tanya_info", "registrasi_umum", 
            "registrasi_manual", "registrasi_pandu", 
            "partial_data", "ambigu"
        ]
        
        if intent not in valid_intents:
            # Logika fallback
            if ":" in content and ("nama" in content.lower() or "nik" in content.lower()):
                intent = "partial_data"
            else:
                intent = "ambigu"
                
    except Exception as e:
        print(f"Error dalam klasifikasi intent: {e}")
        intent = "ambigu"
            
    print(f"DEBUG: LLM Intent -> {intent} (Input: {content})")
    return {"intent": intent}
