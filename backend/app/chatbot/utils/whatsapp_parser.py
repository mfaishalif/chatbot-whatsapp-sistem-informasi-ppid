from typing import Optional, Dict, Any, List

def parse_whatsapp_webhook(webhook_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Parse WhatsApp webhook data to extract message information.
    
    Args:
        webhook_data: Raw webhook payload from WhatsApp
    
    Returns:
        Parsed message data or None if not a valid message
    """
    try:
        entry = webhook_data.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        
        # Get messages
        messages = value.get("messages", [])
        if not messages:
            return None
        
        message = messages[0]
        
        # Extract sender info
        from_number = message.get("from")
        message_id = message.get("id")
        timestamp = message.get("timestamp")
        message_type = message.get("type")
        
        # Parse based on message type
        parsed = {
            "phone_number": from_number,
            "message_id": message_id,
            "timestamp": timestamp,
            "type": message_type,
            "text": None,
            "media_id": None,
            "media_type": None,
            "media_mime_type": None,
            "media_filename": None
        }
        
        if message_type == "text":
            parsed["text"] = message.get("text", {}).get("body", "")
            
        elif message_type == "image":
            image_data = message.get("image", {})
            parsed["media_id"] = image_data.get("id")
            parsed["media_type"] = "image"
            parsed["media_mime_type"] = image_data.get("mime_type", "image/jpeg")
            parsed["media_filename"] = image_data.get("filename", "image.jpg")
            parsed["text"] = image_data.get("caption", "")
            
        elif message_type == "document":
            doc_data = message.get("document", {})
            parsed["media_id"] = doc_data.get("id")
            parsed["media_type"] = "document"
            parsed["media_mime_type"] = doc_data.get("mime_type")
            parsed["media_filename"] = doc_data.get("filename", "document.pdf")
            parsed["text"] = doc_data.get("caption", "")
            
        elif message_type == "audio":
            audio_data = message.get("audio", {})
            parsed["media_id"] = audio_data.get("id")
            parsed["media_type"] = "audio"
            parsed["media_mime_type"] = audio_data.get("mime_type")
            
        elif message_type == "video":
            video_data = message.get("video", {})
            parsed["media_id"] = video_data.get("id")
            parsed["media_type"] = "video"
            parsed["media_mime_type"] = video_data.get("mime_type")
            parsed["text"] = video_data.get("caption", "")
        
        return parsed
        
    except (KeyError, IndexError) as e:
        print(f"Error parsing WhatsApp webhook: {e}")
        return None

def format_whatsapp_text(text: str) -> str:
    """
    Format text for WhatsApp (bold, bullets, etc.).
    
    WhatsApp formatting:
    - *bold*
    - _italic_
    - ~strikethrough~
    - ```monospace```
    """
    # Already formatted text can be sent as-is
    # In the future, we can add formatting conversions here
    return text

def create_text_message(to: str, message: str) -> Dict[str, Any]:
    """
    Create WhatsApp text message payload.
    
    Args:
        to: Recipient phone number
        message: Message text
    
    Returns:
        WhatsApp API message payload
    """
    return {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {
            "preview_url": True,
            "body": format_whatsapp_text(message)
        }
    }

def create_media_message(to: str, media_type: str, media_id: str, caption: Optional[str] = None) -> Dict[str, Any]:
    """
    Create WhatsApp media message payload.
    
    Args:
        to: Recipient phone number
        media_type: "image", "document", "audio", "video"
        media_id: Media ID from WhatsApp upload
        caption: Optional caption for media
    
    Returns:
        WhatsApp API message payload
    """
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": media_type,
        media_type: {
            "id": media_id
        }
    }
    
    if caption and media_type in ["image", "document", "video"]:
        payload[media_type]["caption"] = caption
    
    return payload

def is_webhook_verification(query_params: Dict[str, str]) -> bool:
    """Check if request is webhook verification from WhatsApp."""
    return (
        query_params.get("hub.mode") == "subscribe" and
        "hub.challenge" in query_params and
        "hub.verify_token" in query_params
    )
