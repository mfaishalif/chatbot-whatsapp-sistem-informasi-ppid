"""
File: backend/app/chatbot/nodes/fast_path.py
Deskripsi: Klasifikasi intent berbasis keyword dan regex (Fast Path) untuk menghindari penggunaan LLM yang mahal/lambat jika memungkinkan.
"""
import re
from app.chatbot.state import ChatState

def keyword_classifier(state: ChatState) -> dict:
    """
    Mengklasifikasikan intent berdasarkan kata kunci dan pola regex (Fast Path).
    Mengembalikan {"intent": "nama_intent"} jika ditemukan kecocokan, jika tidak {"intent": None}.
    """
    messages = state['messages']
    if not messages:
        return {"intent": None}
        
    last_message = messages[-1]
    content = last_message.content if hasattr(last_message, 'content') else str(last_message)
    content_lower = content.lower().strip()
    
    # 1. Pencocokan Tepat & Sapaan (Basa Basi)
    # Termasuk: Salam, Ping, Terima Kasih, Bantuan, Menu, Batal
    basa_basi_keywords = [
        "menu", "halo", "hi", "pagi", "siang", "sore", "malam", 
        "assalamualaikum", "assalamu'alaikum", "permisi", "punten", "kulonuwun",
        "tes", "test", "ping", "p", "halo min", "hai min",
        "terima kasih", "makasih", "thanks", "thank you", "ok", "oke", "siap", "baik",
        "help", "bantuan", "tolong", "panduan", "cara pakai",
        "batal", "cancel", "stop", "berhenti", "nggak jadi", "ga jadi", "tidak jadi", "exit", "keluar"
    ]
    
    if content_lower in basa_basi_keywords:
        return {"intent": "basa_basi"}
        
    # Cek juga variasi "batal" dalam frasa
    if any(word in content_lower for word in ["batalkan", "cancel", "stop", "berhenti"]):
        return {"intent": "basa_basi"} # Akan ditangani sebagai pembatalan
    
    # 2. Kata Kunci Kuat untuk Registrasi
    # Formal & Informal
    reg_keywords = [
        "registrasi", "daftar", "form", "formulir", "sign up", "register",
        "mau daftar", "pengen daftar", "ingin daftar", "bikin permohonan", "buat permohonan",
        "ajukan permohonan", "minta informasi", "butuh data", "perlu data"
    ]
    
    # Deteksi Pertanyaan (agar pertanyaan tentang cara daftar tidak memicu registrasi)
    question_indicators = ["apa", "bagaimana", "gimana", "syarat", "cara", "langkah", "prosedur", "tanya", "jelaskan", "maksud"]
    is_question = any(indicator in content_lower for indicator in question_indicators) or "?" in content_lower

    if any(word in content_lower for word in reg_keywords) and not is_question:
        return {"intent": "registrasi_umum"}
        
    # 3. Kata Kunci Kuat untuk Cek Status
    # Formal & Informal
    status_keywords = [
        "status", "cek", "lacak", "tracking", "track", "progress",
        "sampai mana", "gimana status", "kabar permohonan", "nasib permohonan",
        "lihat status", "pantau"
    ]
    if any(word in content_lower for word in status_keywords):
        return {"intent": "cek_status"}
        
    # 4. Pola Regex
    # Pola ID Tiket: PPID-2025-X atau 01/PPID...
    # Cocok dengan: "ppid-", "/ppid", "tiket", "ticket"
    if re.search(r"(ppid-|/ppid|tiket|ticket|nomor\s+registrasi)", content_lower):
        return {"intent": "cek_status"}
        
    # Intent Info (permintaan eksplisit untuk info/bantuan)
    if content_lower in ["info", "informasi"]:
        return {"intent": "tanya_info"}

    # Jika tidak ada kecocokan, kembalikan None untuk memicu fallback ke LLM
    return {"intent": None}
