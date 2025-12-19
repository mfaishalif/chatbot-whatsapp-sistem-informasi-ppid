"""
File: backend/app/api/chatbot.py
Deskripsi: Endpoint untuk interaksi chatbot (Chat, Reset Sesi, Status).
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
from langchain_core.messages import HumanMessage
from app.chatbot.graph import chatbot_graph
import time
from sqlmodel import Session
from app.db.database import get_db

router = APIRouter(prefix="/chatbot", tags=["chatbot"])

# Redis Client
from app.chatbot.utils.redis_client import RedisClient
redis_client = RedisClient()

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    response: str
    intent: Optional[str] = None
    session_active: bool = False

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Menangani pesan chat dari pengguna.
    Menjaga state sesi untuk percakapan multi-turn menggunakan Redis.
    """
    user_id = request.user_id
    message = request.message
    
    # Ambil sesi dari Redis
    state = redis_client.get_session(user_id)
    
    if not state:
        state = {
            "messages": [],
            "user_id": user_id,
            "is_active_session": False,
            "last_activity": time.time(),
            "registration_data": None
        }
    
    # Cek timeout (15 menit)
    if time.time() - state["last_activity"] > 900:
        # Reset sesi
        state["registration_data"] = None
        state["is_active_session"] = False
    
    # Tambahkan pesan pengguna
    state["messages"].append(HumanMessage(content=message))
    state["last_activity"] = time.time()
    
    try:
        # Jalankan chatbot
        result = chatbot_graph.invoke(state)
        
        # Update sesi di Redis
        redis_client.save_session(user_id, result)
        
        # Ambil respons
        messages = result.get("messages", [])
        if messages:
            response_content = messages[-1].content
        else:
            response_content = "Maaf, terjadi kesalahan."
        
        intent = result.get("intent")
        session_active = result.get("registration_data") is not None
        
        return ChatResponse(
            response=response_content,
            intent=intent,
            session_active=session_active
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/reset/{user_id}")
async def reset_session(user_id: str):
    """
    Reset sesi pengguna.
    """
    redis_client.delete_session(user_id)
    return {"message": "Sesi berhasil direset"}

@router.get("/session/{user_id}")
async def get_session(user_id: str):
    """
    Mendapatkan state sesi saat ini (untuk debugging).
    """
    session = redis_client.get_session(user_id)
    
    if not session:
        return {"message": "Tidak ada sesi aktif"}
    
    return {
        "user_id": user_id,
        "message_count": len(session.get("messages", [])),
        "registration_active": session.get("registration_data") is not None,
        "last_activity": session.get("last_activity")
    }

@router.post("/upload")
async def upload_file(
    user_id: str = Form(...),
    file_type: str = Form(...),
    file: UploadFile = File(...)
):
    """
    Upload file untuk pendaftaran.
    Alternatif upload base64 via chat.
    
    Args:
        user_id: ID Pengguna
        file_type: 'ktp' atau 'tor'
        file: File yang diupload
    """
    from app.chatbot.utils.file_handler import save_uploaded_file
    
    try:
        # Baca konten file
        file_content = await file.read()
        
        # Simpan file
        success, result = save_uploaded_file(
            file_content, 
            user_id, 
            file_type, 
            file.filename
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=result)
        
        return {
            "message": "File berhasil diupload",
            "file_path": result,
            "file_type": file_type
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload gagal: {str(e)}")

@router.get("/status")
async def get_chatbot_status(session: Session = Depends(get_db)):
    """
    Mendapatkan status engine RAG dan vector store.
    """
    from app.models.content_items import ContentItem
    from sqlalchemy import func
    
    try:
        # Hitung total item konten (informasi terindeks)
        vector_count = session.query(func.count(ContentItem.id)).scalar()
        
        return {
            "status": "ready",
            "vector_count": vector_count,
            "redis_connected": redis_client.client is not None
        }
    except Exception as e:
        return {
            "status": "error",
            "detail": str(e),
            "vector_count": 0,
            "redis_connected": redis_client.client is not None
        }
