"""
File: backend/app/chatbot/utils/whatsapp_parser.py
Deskripsi: Parser untuk webhook WhatsApp dan pembuat payload pesan.
"""
from typing import Optional, Dict, Any, List

def parse_whatsapp_webhook(webhook_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Mem-parsing data webhook WhatsApp untuk mengekstrak informasi pesan.
    
    Args:
        webhook_data: Payload webhook mentah dari WhatsApp
    
    Returns:
        Data pesan yang diparsing atau None jika bukan pesan yang valid
    """
    try:
        entry = webhook_data.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        
        # Cek status
        statuses = value.get("statuses", [])
        if statuses:
            status = statuses[0]
            return {
                "type": "status",
                "status": status.get("status"),
                "message_id": status.get("id"),
                "recipient_id": status.get("recipient_id"),
                "errors": status.get("errors")
            }

        # Ambil pesan
        messages = value.get("messages", [])
        if not messages:
            return None
        
        message = messages[0]
        
        # Ekstrak info pengirim
        from_number = message.get("from")
        message_id = message.get("id")
        timestamp = message.get("timestamp")
        message_type = message.get("type")
        
        # Parsing berdasarkan tipe pesan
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
        print(f"Error parsing webhook WhatsApp: {e}")
        return None

def format_whatsapp_text(text: str) -> str:
    """
    Memformat teks untuk WhatsApp (tebal, bullet, dll).
    
    Pemformatan WhatsApp:
    - *tebal*
    - _miring_
    - ~coret~
    - ```monospace```
    """
    # Teks yang sudah diformat bisa dikirim apa adanya
    # Di masa depan, kita bisa menambahkan konversi format di sini
    return text

def create_text_message(to: str, message: str) -> Dict[str, Any]:
    """
    Membuat payload pesan teks WhatsApp.
    
    Args:
        to: Nomor telepon penerima
        message: Teks pesan
    
    Returns:
        Payload pesan API WhatsApp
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
    Membuat payload pesan media WhatsApp.
    
    Args:
        to: Nomor telepon penerima
        media_type: "image", "document", "audio", "video"
        media_id: ID Media dari upload WhatsApp
        caption: Caption opsional untuk media
    
    Returns:
        Payload pesan API WhatsApp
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
    """Memeriksa apakah permintaan adalah verifikasi webhook dari WhatsApp."""
    return (
        query_params.get("hub.mode") == "subscribe" and
        "hub.challenge" in query_params and
        "hub.verify_token" in query_params
    )
