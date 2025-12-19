"""
File: backend/app/chatbot/nodes/fast_path.py
Deskripsi: Klasifikasi intent berbasis keyword dan regex (Fast Path) dengan fuzzy matching untuk typo handling.
"""
import re
from app.chatbot.state import ChatState

# === TYPO CORRECTION DICTIONARY ===
# Common typos -> correct spelling
TYPO_CORRECTIONS = {
    # Registrasi typos
    "regristrasi": "registrasi",
    "registasi": "registrasi",
    "regitrasi": "registrasi",
    "registrsi": "registrasi",
    "registrassi": "registrasi",
    "regist": "registrasi",
    "regsiter": "register",
    "rigister": "register",
    # Permohonan typos
    "permohonn": "permohonan",
    "permohonana": "permohonan",
    "prmohonan": "permohonan",
    "permohnan": "permohonan",
    "pemohonan": "permohonan",
    # Informasi typos
    "informsi": "informasi",
    "infomasi": "informasi",
    "informasii": "informasi",
    "imformasi": "informasi",
    "inforamsi": "informasi",
    # Status typos
    "statuss": "status",
    "staus": "status",
    "satus": "status",
    "statsu": "status",
    # Daftar typos
    "daftra": "daftar",
    "dftar": "daftar",
    "daftrar": "daftar",
    # Formulir typos
    "formullir": "formulir",
    "forumlir": "formulir",
    "formuli": "formulir",
    # Other common typos
    "ppdi": "ppid",
    "pidd": "ppid",
    "bojonegro": "bojonegoro",
    "bojonegor": "bojonegoro",
}

def correct_typos(text: str) -> str:
    """Correct common typos in text."""
    words = text.split()
    corrected_words = []
    for word in words:
        corrected = TYPO_CORRECTIONS.get(word.lower(), word)
        corrected_words.append(corrected)
    return " ".join(corrected_words)

def fuzzy_match(text: str, patterns: list, threshold: float = 0.8) -> bool:
    """
    Simple fuzzy matching - checks if any word in text is similar to patterns.
    Uses character-level similarity for short words.
    """
    from difflib import SequenceMatcher
    
    words = text.lower().split()
    for word in words:
        for pattern in patterns:
            if len(word) >= 4 and len(pattern) >= 4:
                ratio = SequenceMatcher(None, word, pattern.lower()).ratio()
                if ratio >= threshold:
                    return True
    return False

def keyword_classifier(state: ChatState) -> dict:
    """
    Mengklasifikasikan intent berdasarkan kata kunci dan pola regex (Fast Path).
    Dengan typo correction dan fuzzy matching.
    Mengembalikan {"intent": "nama_intent"} jika ditemukan kecocokan, jika tidak {"intent": None}.
    """
    messages = state['messages']
    if not messages:
        return {"intent": None}
        
    last_message = messages[-1]
    content = last_message.content if hasattr(last_message, 'content') else str(last_message)
    content_lower = content.lower().strip()
    
    # Apply typo correction
    content_corrected = correct_typos(content_lower)
    
    # 1. Pencocokan Tepat & Sapaan (Basa Basi) - Expanded
    basa_basi_keywords = [
        # Salam formal
        "menu", "halo", "hai", "hi", "hey", "pagi", "siang", "sore", "malam",
        "assalamualaikum", "assalamu'alaikum", "wassalamualaikum", "waalaikumsalam",
        "permisi", "punten", "kulonuwun", "sugeng", "sugeng enjing",
        # Salam informal
        "tes", "test", "ping", "p", "halo min", "hai min", "hallo", "haloo", "halloo",
        "kak", "min", "admin", "mas", "mbak", "pak", "bu",
        # Thanks
        "terima kasih", "makasih", "makasi", "matur nuwun", "matur suwun",
        "thanks", "thank you", "thx", "tq", "ty",
        # Acknowledgment
        "ok", "oke", "okey", "siap", "baik", "sip", "mantap", "iya", "ya", "yup", "yap",
        # Help
        "help", "bantuan", "tolong", "panduan", "cara pakai", "petunjuk",
        # Cancel
        "batal", "cancel", "stop", "berhenti", "nggak jadi", "ga jadi", "gak jadi", 
        "tidak jadi", "gajadi", "exit", "keluar", "udahan", "selesai"
    ]
    
    if content_lower in basa_basi_keywords or content_corrected in basa_basi_keywords:
        return {"intent": "basa_basi"}
        
    # Check cancel phrases
    cancel_phrases = ["batalkan", "cancel", "stop", "berhenti", "gak jadi", "ga jadi", "tidak jadi"]
    if any(word in content_lower for word in cancel_phrases):
        return {"intent": "basa_basi"}
    
    # 2. Kata Kunci untuk Registrasi - Expanded with typo handling
    reg_keywords = [
        # Formal
        "registrasi", "daftar", "form", "formulir", "register", "signup", "sign up",
        "pendaftaran", "mendaftar", "pengajuan",
        # Informal
        "mau daftar", "pengen daftar", "ingin daftar", "mw daftar", "mo daftar",
        "bikin permohonan", "buat permohonan", "ajukan permohonan", "submit permohonan",
        "minta informasi", "butuh data", "perlu data", "mau data", "minta data",
        # Action oriented
        "mulai daftar", "isi form", "isian", "pengisian"
    ]
    
    # Deteksi Pertanyaan - Expanded
    question_indicators = [
        "apa", "bagaimana", "gimana", "gmn", "gmna", "kenapa", "mengapa", "knp",
        "syarat", "cara", "langkah", "prosedur", "tanya", "jelaskan", "jelasin",
        "maksud", "maksudnya", "sebutkan", "hak-hak", "berapa", "kapan", "dimana",
        "siapa", "mana", "apakah", "bolehkah", "bisakah"
    ]
    is_question = any(indicator in content_lower for indicator in question_indicators) or "?" in content_lower

    # Check registration with typo correction
    # BUT exclude if "ppid" is mentioned (likely asking about ppid info, not registering)
    is_about_ppid = "ppid" in content_corrected
    if (any(word in content_corrected for word in reg_keywords) or 
        fuzzy_match(content_corrected, ["registrasi", "pendaftaran", "permohonan"])):
        if not is_question and not is_about_ppid:
            return {"intent": "registrasi_umum"}

        
    # 3. Kata Kunci untuk Cek Status - Expanded
    status_keywords = [
        # Formal
        "status", "cek", "lacak", "tracking", "track", "progress", "proses",
        # Informal
        "sampai mana", "gimana status", "gmn status", "kabar permohonan", 
        "nasib permohonan", "lihat status", "pantau", "update", "perkembangan",
        "sudah sampai", "udah sampai", "sdh sampai", "udh sampai",
        "sudah jadi", "udah jadi", "kapan selesai"
    ]
    if any(word in content_corrected for word in status_keywords):
        return {"intent": "cek_status"}
        
    # 4. Pola Regex untuk ID Tiket
    if re.search(r"(ppid-|/ppid|tiket|ticket|nomor\s*registrasi|no\s*reg)", content_corrected):
        return {"intent": "cek_status"}
        
    # Simple info request
    if content_corrected in ["info", "informasi"]:
        return {"intent": "tanya_info"}

    # 5. Kata Kunci untuk Tanya Info - Greatly Expanded
    tanya_info_keywords = [
        # Question starters
        "apa itu", "apa saja", "apasaja", "apa yang", "jelaskan", "jelasin",
        "ceritakan", "tentang", "sebutkan", "sebut", "definisi", "pengertian",
        # PPID specific
        "informasi dikecualikan", "dikecualikan", "tidak dikecualikan",
        "hak pemohon", "hak-hak", "hak-hak pemohon", "kewajiban pemohon",
        "visi misi", "visi dan misi", "visi", "misi",
        "tugas dan fungsi", "tugas fungsi", "tugas", "fungsi",
        "struktur organisasi", "struktur", "organisasi",
        "profil ppid", "profil", "tentang ppid", "mengenai ppid",
        "lambang daerah", "makna lambang", "lambang", "logo",
        "syarat permohonan", "persyaratan", "syarat", "ketentuan",
        "prosedur", "alur", "proses pengajuan", "tata cara",
        "form keberatan", "cara keberatan", "pengajuan keberatan", "keberatan",
        # General info
        "berapa lama", "waktu proses", "biaya", "gratis", "bayar",
        "jam kerja", "jam buka", "alamat kantor", "lokasi", "kontak"
    ]
    
    if any(kw in content_corrected for kw in tanya_info_keywords):
        return {"intent": "tanya_info"}
    
    # 6. Pola pertanyaan umum -> tanya_info (with expanded context words)
    context_words = ["ppid", "informasi", "permohonan", "form", "dokumen", "data", "publik", "layanan"]
    if is_question and not any(word in content_corrected for word in ["status", "tiket", "lacak", "cek"]):
        if any(word in content_corrected for word in context_words):
            return {"intent": "tanya_info"}

    # 7. Fuzzy fallback for registration-like messages
    if fuzzy_match(content_corrected, ["registrasi", "pendaftaran", "permohonan", "formulir"]) and not is_question:
        return {"intent": "registrasi_umum"}

    # Jika tidak ada kecocokan, kembalikan None untuk memicu fallback ke LLM
    return {"intent": None}
