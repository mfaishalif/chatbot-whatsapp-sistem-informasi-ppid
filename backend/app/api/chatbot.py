from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import Dict, Any, Optional
from langchain_core.messages import HumanMessage
from app.chatbot.graph import chatbot_graph
import time

router = APIRouter(prefix="/chatbot", tags=["chatbot"])

# In-memory session store (for demo - use Redis in production)
sessions: Dict[str, Dict[str, Any]] = {}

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
    Handle chat messages from users.
    Maintains session state for multi-turn conversations.
    """
    user_id = request.user_id
    message = request.message
    
    # Get or create session
    if user_id not in sessions:
        sessions[user_id] = {
            "messages": [],
            "user_id": user_id,
            "is_active_session": False,
            "last_activity": time.time(),
            "registration_data": None
        }
    
    state = sessions[user_id]
    
    # Check for timeout (15 minutes)
    if time.time() - state["last_activity"] > 900:
        # Reset session
        state["registration_data"] = None
        state["is_active_session"] = False
    
    # Add user message
    state["messages"].append(HumanMessage(content=message))
    state["last_activity"] = time.time()
    
    try:
        # Run chatbot
        result = chatbot_graph.invoke(state)
        
        # Update session
        sessions[user_id] = result
        
        # Get response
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
    Reset a user's session.
    """
    if user_id in sessions:
        del sessions[user_id]
    return {"message": "Session reset successfully"}

@router.get("/session/{user_id}")
async def get_session(user_id: str):
    """
    Get the current session state (for debugging).
    """
    if user_id not in sessions:
        return {"message": "No active session"}
    
    session = sessions[user_id]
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
    Upload a file for registration.
    Alternative to base64 upload via chat.
    
    Args:
        user_id: User identifier
        file_type: 'ktp' or 'tor'
        file: The file to upload
    """
    from app.chatbot.utils.file_handler import save_uploaded_file
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Save file
        success, result = save_uploaded_file(
            file_content, 
            user_id, 
            file_type, 
            file.filename
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=result)
        
        return {
            "message": "File uploaded successfully",
            "file_path": result,
            "file_type": file_type
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
