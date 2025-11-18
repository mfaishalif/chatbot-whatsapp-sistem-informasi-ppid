"""
File: backend/app/api/whatsapp.py
Deskripsi: Endpoint untuk integrasi WhatsApp Cloud API (Webhook, Send Message).
"""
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
from app.chatbot.utils.redis_client import RedisClient
from langchain_core.messages import HumanMessage

# Konfigurasi logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# Redis client untuk penyimpanan sesi
redis_client = RedisClient()

# WhatsApp client
wa_client = WhatsAppClient()

@router.get("/whatsapp/webhook")
async def verify_webhook(request: Request):
    """
    Menangani verifikasi webhook WhatsApp.
    Meta mengirimkan ini saat setup webhook.
    """
    query_params = dict(request.query_params)
    
    if not is_webhook_verification(query_params):
        logger.warning("Permintaan verifikasi webhook tidak valid")
        return Response(content="Invalid verification request", status_code=403)
    
    # Verifikasi token
    verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "your_verify_token_here")
    
    if query_params.get("hub.verify_token") != verify_token:
        logger.error("Token verifikasi tidak cocok")
        return Response(content="Verification token mismatch", status_code=403)
    
    # Kembalikan challenge
    challenge = query_params.get("hub.challenge")
    logger.info("Webhook berhasil diverifikasi")
    return PlainTextResponse(content=challenge)

@router.post("/whatsapp/webhook")
async def receive_message(request: Request):
    """
    Menangani pesan masuk dari WhatsApp.
    """
    try:
        body = await request.json()
        logger.info(f"Menerima webhook: {body}")
        
        # Parse pesan
        parsed = parse_whatsapp_webhook(body)
        
        if not parsed:
            logger.info("Tidak ada pesan valid dalam webhook")
            return Response(status_code=200)
            
        # Tangani pembaruan status
        if parsed.get("type") == "status":
            status = parsed.get("status")
            errors = parsed.get("errors", [])
            
            if status == "failed" and errors:
                for error in errors:
                    if error.get("code") == 130497:
                        logger.error("WhatsApp API Error 130497: Akun bisnis dibatasi. Harap tambahkan metode pembayaran di Pengaturan Bisnis Meta untuk membuka pesan ke Indonesia (+62).")
                    else:
                        logger.error(f"Pesan WhatsApp Gagal: {error.get('message')} (Kode: {error.get('code')})")
            else:
                logger.info(f"Menerima pembaruan status: {parsed}")
                
            return Response(status_code=200)
        
        phone_number = parsed["phone_number"]
        message_type = parsed["type"]
        message_id = parsed["message_id"]
        
        # 1. Cek Rate Limiting
        # Batas: 10 pesan per 60 detik
        if not redis_client.check_rate_limit(phone_number, limit=10, window=60):
            logger.warning(f"Rate limit terlampaui untuk {phone_number}")
            
            # Kirim pesan peringatan (idealnya hanya sekali per window, tapi sederhana untuk sekarang)
            # Untuk menghindari spam peringatan, kita bisa cek jika sudah diperingatkan,
            # tapi untuk MVP kita kirim saja.
            warning_msg = "⚠️ *Peringatan Sistem*\n\nAnda mengirim pesan terlalu cepat. Mohon tunggu sebentar sebelum mengirim pesan lagi."
            payload = create_text_message(phone_number, warning_msg)
            wa_client.send_message(phone_number, payload)
            
            return Response(status_code=200) # Return 200 untuk menghentikan retry
        
        # Tandai pesan sebagai dibaca
        wa_client.mark_message_read(message_id)
        
        # Tangani pesan media (unduh dan konversi ke format upload)
        if parsed["media_id"]:
            message_text = await _handle_media_message(parsed, phone_number)
        else:
            message_text = parsed["text"] or ""
        
        # Ambil atau buat sesi
        state = redis_client.get_session(phone_number)
        
        if not state:
            state = {
                "messages": [],
                "user_id": phone_number,
                "is_active_session": False,
                "last_activity": time.time(),
                "registration_data": None
            }
        
        # Cek timeout (15 menit)
        if time.time() - state["last_activity"] > 900:
            state["registration_data"] = None
            state["is_active_session"] = False
        
        # Tambahkan pesan pengguna
        state["messages"].append(HumanMessage(content=message_text))
        state["last_activity"] = time.time()
        
        # Jalankan chatbot
        result = chatbot_graph.invoke(state)
        
        # Update sesi
        redis_client.save_session(phone_number, result)
        
        # Ambil respons
        messages = result.get("messages", [])
        if messages:
            response_content = messages[-1].content
        else:
            response_content = "Maaf, terjadi kesalahan."
        
        # Kirim respons via WhatsApp
        logger.info(f"Respons Bot: {response_content}")
        message_payload = create_text_message(phone_number, response_content)
        wa_client.send_message(phone_number, message_payload)
        
        return Response(status_code=200)
        
    except Exception as e:
        logger.error(f"Error memproses webhook: {e}", exc_info=True)
        # Selalu return 200 ke WhatsApp untuk menghindari retry
        return Response(status_code=200)

async def _handle_media_message(parsed: Dict[str, Any], phone_number: str) -> str:
    """
    Mengunduh media dari WhatsApp dan mengonversi ke format upload chatbot.
    
    Returns:
        String perintah upload untuk chatbot atau pesan error
    """
    media_id = parsed["media_id"]
    media_type = parsed["media_type"]
    filename = parsed["media_filename"]
    
    # Tentukan tipe file untuk chatbot
    if media_type == "image":
        chatbot_type = "ktp"  # Asumsikan gambar adalah KTP
    elif media_type == "document":
        chatbot_type = "tor"  # Asumsikan dokumen adalah TOR
    else:
        return "Maaf, hanya gambar dan dokumen yang didukung."
    
    # Unduh media
    # Gunakan path absolut sesuai konfigurasi
    base_upload_dir = Path(os.getenv("UPLOAD_DIR", "uploads"))
    save_dir = base_upload_dir / "whatsapp" / phone_number
    save_path = save_dir / f"{uuid.uuid4()}_{filename}"
    
    if media_id.startswith("SIMULATED_FILE:"):
        # Mode simulasi: Salin file lokal alih-alih mengunduh
        try:
            source_path = media_id.split(":", 1)[1]
            import shutil
            save_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source_path, save_path)
            local_path = str(save_path)
            logger.info(f"Salin media simulasi dari {source_path} ke {local_path}")
        except Exception as e:
            logger.error(f"Error menyalin file simulasi: {e}")
            return "Maaf, gagal memproses file simulasi."
    else:
        local_path = wa_client.download_media(media_id, save_path)
    
    if not local_path:
        return "Maaf, gagal mengunduh file. Silakan coba lagi."
    
    # Baca file dan konversi ke base64
    try:
        with open(local_path, 'rb') as f:
            import base64
            file_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Buat perintah upload yang dimengerti chatbot
        upload_cmd = f"upload:{chatbot_type}:{filename}:{file_data}"
        
        return upload_cmd
        
    except Exception as e:
        logger.error(f"Error memproses file media: {e}")
        return "Maaf, gagal memproses file. Silakan coba lagi."

@router.get("/whatsapp/status")
async def whatsapp_status():
    """Cek status integrasi WhatsApp."""
    configured = bool(os.getenv("WHATSAPP_ACCESS_TOKEN") and os.getenv("WHATSAPP_PHONE_NUMBER_ID"))
    
    return {
        "configured": configured,
        "phone_number_id": os.getenv("WHATSAPP_PHONE_NUMBER_ID", "NOT_SET"),
        "phone_number_id": os.getenv("WHATSAPP_PHONE_NUMBER_ID", "NOT_SET"),
        "redis_connected": redis_client.client is not None,
        "api_version": os.getenv("WHATSAPP_API_VERSION", "v21.0")
    }

@router.post("/whatsapp/send-test")
async def send_test_message(phone_number: str, message: str):
    """
    Kirim pesan tes (untuk debugging).
    """
    payload = create_text_message(phone_number, message)
    success = wa_client.send_message(phone_number, payload)
    
    if success:
        return {"status": "sent", "to": phone_number}
    else:
        raise HTTPException(status_code=500, detail="Gagal mengirim pesan")
