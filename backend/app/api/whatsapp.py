from fastapi import APIRouter, Request, Response, HTTPException
from fastapi.responses import PlainTextResponse
import logging
import os
from typing import Dict, Any
import time
from pathlib import Path
import uuid

from app.chatbot.graph import chatbot_graph
from app.chatbot.utils.whatsapp_parser import (
    parse_whatsapp_webhook,
    create_text_message,
    is_webhook_verification
)
from app.chatbot.utils.whatsapp_client import WhatsAppClient
from langchain_core.messages import HumanMessage

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory session store (same as chatbot API)
sessions: Dict[str, Dict[str, Any]] = {}

# WhatsApp client
wa_client = WhatsAppClient()

@router.get("/whatsapp/webhook")
async def verify_webhook(request: Request):
    """
    Handle WhatsApp webhook verification.
    Meta sends this during webhook setup.
    """
    query_params = dict(request.query_params)
    
    if not is_webhook_verification(query_params):
        logger.warning("Invalid webhook verification request")
        return Response(content="Invalid verification request", status_code=403)
    
    # Verify the token
    verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "your_verify_token_here")
    
    if query_params.get("hub.verify_token") != verify_token:
        logger.error("Verification token mismatch")
        return Response(content="Verification token mismatch", status_code=403)
    
    # Return the challenge
    challenge = query_params.get("hub.challenge")
    logger.info("Webhook verified successfully")
    return PlainTextResponse(content=challenge)

@router.post("/whatsapp/webhook")
async def receive_message(request: Request):
    """
    Handle incoming messages from WhatsApp.
    """
    try:
        body = await request.json()
        logger.info(f"Received webhook: {body}")
        
        # Parse the message
        parsed = parse_whatsapp_webhook(body)
        
        if not parsed:
            logger.info("No valid message in webhook")
            return Response(status_code=200)
        
        phone_number = parsed["phone_number"]
        message_type = parsed["type"]
        message_id = parsed["message_id"]
        
        # Mark message as read
        wa_client.mark_message_read(message_id)
        
        # Handle media messages (download and convert to upload format)
        if parsed["media_id"]:
            message_text = await _handle_media_message(parsed, phone_number)
        else:
            message_text = parsed["text"] or ""
        
        # Get or create session
        if phone_number not in sessions:
            sessions[phone_number] = {
                "messages": [],
                "user_id": phone_number,
                "is_active_session": False,
                "last_activity": time.time(),
                "registration_data": None
            }
        
        state = sessions[phone_number]
        
        # Check for timeout (15 minutes)
        if time.time() - state["last_activity"] > 900:
            state["registration_data"] = None
            state["is_active_session"] = False
        
        # Add user message
        state["messages"].append(HumanMessage(content=message_text))
        state["last_activity"] = time.time()
        
        # Run chatbot
        result = chatbot_graph.invoke(state)
        
        # Update session
        sessions[phone_number] = result
        
        # Get response
        messages = result.get("messages", [])
        if messages:
            response_content = messages[-1].content
        else:
            response_content = "Maaf, terjadi kesalahan."
        
        # Send response via WhatsApp
        message_payload = create_text_message(phone_number, response_content)
        wa_client.send_message(phone_number, message_payload)
        
        return Response(status_code=200)
        
    except Exception as e:
        logger.error(f"Error processing webhook: {e}", exc_info=True)
        # Always return 200 to WhatsApp to avoid retries
        return Response(status_code=200)

async def _handle_media_message(parsed: Dict[str, Any], phone_number: str) -> str:
    """
    Download media from WhatsApp and convert to chatbot upload format.
    
    Returns:
        Upload command string for chatbot or error message
    """
    media_id = parsed["media_id"]
    media_type = parsed["media_type"]
    filename = parsed["media_filename"]
    
    # Determine file type for chatbot
    if media_type == "image":
        chatbot_type = "ktp"  # Assume images are KTP
    elif media_type == "document":
        chatbot_type = "tor"  # Assume documents are TOR
    else:
        return "Maaf, hanya gambar dan dokumen yang didukung."
    
    # Download media
    save_dir = Path("uploads") / "whatsapp" / phone_number
    save_path = save_dir / f"{uuid.uuid4()}_{filename}"
    
    local_path = wa_client.download_media(media_id, save_path)
    
    if not local_path:
        return "Maaf, gagal mengunduh file. Silakan coba lagi."
    
    # Read file and convert to base64
    try:
        with open(local_path, 'rb') as f:
            import base64
            file_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Create upload command that chatbot understands
        upload_cmd = f"upload:{chatbot_type}:{filename}:{file_data}"
        
        return upload_cmd
        
    except Exception as e:
        logger.error(f"Error processing media file: {e}")
        return "Maaf, gagal memproses file. Silakan coba lagi."

@router.get("/whatsapp/status")
async def whatsapp_status():
    """Check WhatsApp integration status."""
    configured = bool(os.getenv("WHATSAPP_ACCESS_TOKEN") and os.getenv("WHATSAPP_PHONE_NUMBER_ID"))
    
    return {
        "configured": configured,
        "phone_number_id": os.getenv("WHATSAPP_PHONE_NUMBER_ID", "NOT_SET"),
        "active_sessions": len(sessions),
        "api_version": os.getenv("WHATSAPP_API_VERSION", "v21.0")
    }

@router.post("/whatsapp/send-test")
async def send_test_message(phone_number: str, message: str):
    """
    Send a test message (for debugging).
    """
    payload = create_text_message(phone_number, message)
    success = wa_client.send_message(phone_number, payload)
    
    if success:
        return {"status": "sent", "to": phone_number}
    else:
        raise HTTPException(status_code=500, detail="Failed to send message")
