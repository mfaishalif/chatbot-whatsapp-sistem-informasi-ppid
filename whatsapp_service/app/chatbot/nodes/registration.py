"""
File: backend/app/chatbot/nodes/registration.py
Deskripsi: Node untuk menangani alur registrasi permohonan informasi.
Mengelola state percakapan, validasi input, navigasi (back/edit), dan penyimpanan data.
"""
import re
from app.chatbot.state import ChatState, RegistrationData
from langchain_core.messages import AIMessage

QUESTIONS = [
    "Silakan ketik Nama Lengkap Anda (sesuai KTP):",
    "Silakan ketik NIK Anda (16 digit angka):",
    "Silakan ketik Alamat lengkap Anda:",
    "Silakan ketik Pekerjaan Anda:",
    "Silakan ketik Email aktif Anda:",
    "Silakan ketik Nomor HP/WhatsApp aktif Anda:",
    "Rincian Informasi apa yang Anda butuhkan?",
    "Apa tujuan penggunaan informasi tersebut?",
    "Bagaimana cara Anda ingin memperoleh informasi? (Ketik 'Melihat', 'Mendengarkan', atau 'Salinan')",
    "Bagaimana cara Anda ingin mendapatkan salinan? (Ketik 'Langsung', 'Kurir', 'Pos', 'Faksimili', atau 'Email')",
    "Upload KTP (Ketik 'upload:ktp:namafile.jpg:base64data' atau 'skip' jika tidak bisa upload via chat)",
    "Upload Term of Reference - Opsional (Ketik 'upload:tor:namafile.pdf:base64data' atau 'skip')",
    "Konfirmasi" # Langkah khusus
]

KEYS = [
    "nama", "nik", "alamat", "pekerjaan", "email", "no_hp", 
    "rincian_informasi", "tujuan_penggunaan", 
    "cara_memperoleh", "cara_mendapat",
    "ktp_file", "tor_file"
]

FIELD_MAPPING = {
    "nama": 0,
    "nik": 1,
    "alamat": 2,
    "pekerjaan": 3, "kerja": 3,
    "email": 4,
    "hp": 5, "whatsapp": 5, "nomor": 5, "wa": 5,
    "rincian": 6, "informasi": 6,
    "tujuan": 7,
    "peroleh": 8, "melihat": 8, "salinan": 8, "dengar": 8,
    "dapat": 9, "ambil": 9, "langsung": 9, "kurir": 9, "pos": 9, "fax": 9,
    "ktp": 10,
    "tor": 11
}

from app.chatbot.utils.extraction import extract_data

def validate_input(step: int, content: str) -> tuple[bool, str]:
    """
    Memvalidasi input pengguna untuk setiap langkah.
    Mengembalikan (is_valid, validated_content_or_error_message)
    """
    content = content.strip()
    
    if step == 0: # Nama
        # Gunakan pembersihan sederhana atau ekstraksi LLM jika diperlukan
        cleaned = extract_data("nama", content)
        return True, cleaned
        
    elif step == 1: # NIK
        # Ekstraksi cerdas
        extracted = extract_data("nik", content)
        if extracted:
            return True, extracted
        return False, "NIK harus berupa 16 digit angka. Silakan coba lagi."
            
    elif step == 2: # Alamat
        cleaned = extract_data("alamat", content)
        return True, cleaned

    elif step == 3: # Pekerjaan
        cleaned = extract_data("pekerjaan", content)
        return True, cleaned
            
    elif step == 4: # Email
        extracted = extract_data("email", content)
        if extracted:
            return True, extracted
        return False, "Format email tidak valid. Silakan coba lagi."
            
    elif step == 5: # No HP
        extracted = extract_data("phone", content)
        if extracted:
            return True, extracted
        return False, "Nomor HP harus berupa angka dan valid. Silakan coba lagi."
            
    elif step == 6: # Rincian
        cleaned = extract_data("rincian_informasi", content)
        return True, cleaned
        
    elif step == 7: # Tujuan
        cleaned = extract_data("tujuan_penggunaan", content)
        return True, cleaned
            
    elif step == 8: # Cara Memperoleh
        if "lihat" in content.lower() or "baca" in content.lower():
            return True, "Melihat/Membaca/Mendengarkan"
        elif "dengar" in content.lower():
            return True, "Melihat/Membaca/Mendengarkan"
        elif "salinan" in content.lower():
            return True, "Mendapatkan Salinan Informasi"
        else:
            return False, "Mohon pilih 'Melihat', 'Mendengarkan', atau 'Salinan'."
            
    elif step == 9: # Cara Mendapat
        if "langsung" in content.lower():
            return True, "Mengambil Langsung"
        elif "kurir" in content.lower():
            return True, "Kurir"
        elif "pos" in content.lower():
            return True, "Pos"
        elif "fax" in content.lower() or "faksimili" in content.lower():
            return True, "Faksimili"
        elif "email" in content.lower():
            return True, "Email"
        else:
            return False, "Mohon pilih 'Langsung', 'Kurir', 'Pos', 'Faksimili', atau 'Email'."
    elif step == 10: # KTP Upload
        # Format: upload:ktp:filename.jpg:base64data
        # Atau: skip
        if content.lower().strip() == "skip":
            return True, "skip"
        
        if content.startswith("upload:"):
            parts = content.split(":", 3)
            if len(parts) != 4:
                return False, "Format upload salah. Gunakan: upload:ktp:namafile.jpg:base64data"
            
            _, file_type, filename, base64_data = parts
            
            if file_type != "ktp":
                return False, "Tipe file harus 'ktp'"
            
            # Kita akan memproses file di logika utama
            return True, content
        else:
            return False, "Mohon upload file dengan format: upload:ktp:namafile.jpg:base64data atau ketik 'skip'"
            
    elif step == 11: # TOR Upload (Opsional)
        # Selalu izinkan skip untuk field opsional
        if content.lower().strip() == "skip":
            return True, "skip"
        
        if content.startswith("upload:"):
            parts = content.split(":", 3)
            if len(parts) != 4:
                return False, "Format upload salah. Gunakan: upload:tor:namafile.pdf:base64data"
            
            _, file_type, filename, base64_data = parts
            
            if file_type != "tor":
                return False, "Tipe file harus 'tor'"
            
            return True, content
        else:
            return False, "Mohon upload file dengan format: upload:tor:namafile.pdf:base64data atau ketik 'skip'"
            
    return True, content

def format_confirmation(data: RegistrationData) -> str:
    ktp_status = "✓ Uploaded" if data.get('ktp_file') and data.get('ktp_file') != "skip" else "✗ Not uploaded"
    tor_status = "✓ Uploaded" if data.get('tor_file') and data.get('tor_file') != "skip" else "✗ Not uploaded"
    
    return (
        "Berikut adalah data permohonan Anda:\n\n"
        f"1. Nama: {data.get('nama')}\n"
        f"2. NIK: {data.get('nik')}\n"
        f"3. Alamat: {data.get('alamat')}\n"
        f"4. Pekerjaan: {data.get('pekerjaan')}\n"
        f"5. Email: {data.get('email')}\n"
        f"6. No HP: {data.get('no_hp')}\n"
        f"7. Rincian: {data.get('rincian_informasi')}\n"
        f"8. Tujuan: {data.get('tujuan_penggunaan')}\n"
        f"9. Cara Memperoleh: {data.get('cara_memperoleh')}\n"
        f"10. Cara Mendapat: {data.get('cara_mendapat')}\n"
        f"11. KTP: {ktp_status}\n"
        f"12. Term of Reference: {tor_status}\n\n"
        "Apakah data tersebut sudah benar? (Ya/Tidak)"
    )

# --- Registration Preview ---
REGISTRATION_PREVIEW = """
📋 *Persiapan Permohonan Informasi*

Sebelum memulai, pastikan Anda telah menyiapkan:
1. *Foto KTP* (Wajib)
2. *Term of Reference/Proposal* (Opsional, jika ada)

Kami akan menanyakan data berikut:
1. Nama Lengkap
2. NIK (16 digit)
3. Alamat
4. Pekerjaan
5. Email
6. Nomor HP/WA
7. Rincian Informasi yang Dibutuhkan
8. Tujuan Penggunaan Informasi
9. Cara Memperoleh Informasi (Melihat/Salinan)
10. Cara Mendapat Salinan (Email/Langsung/Pos)

Apakah Anda sudah siap melanjutkan?
(Ketik *'Lanjut'* atau *'Siap'* untuk memulai, atau *'Batal'* jika tidak jadi)
"""

def registration_node(state: ChatState) -> dict:
    """
    Menangani intent dan alur registrasi.
    """
    intent = state.get("intent")
    messages = state['messages']
    last_message = messages[-1].content
    
    # Tangani intent spesifik (Manual/Pandu)
    if intent == "registrasi_manual":
        return {"messages": [AIMessage(content="Baik, untuk pendaftaran manual, silakan kunjungi: https://ppid.bojonegorokab.go.id/form-permohonan/")]}
    
    # Inisialisasi data jika belum ada
    reg_data = state.get("registration_data")
    if not reg_data:
        # Mulai alur
        reg_data = {
            "nama": None, "nik": None, "alamat": None, "pekerjaan": None, "email": None, "no_hp": None,
            "rincian_informasi": None, "tujuan_penggunaan": None, 
            "cara_memperoleh": None, "cara_mendapat": None,
            "ktp_file": None, "tor_file": None,
            "step": -1 # Mulai di Intro/Preview
        }
        
        # Jika intent adalah "registrasi_umum" atau "registrasi_pandu", tampilkan preview dulu
        return {
            "messages": [AIMessage(content=REGISTRATION_PREVIEW)],
            "registration_data": reg_data
        }

    # Proses alur aktif
    step = reg_data["step"]
    
    # --- Step -1: Intro / Konfirmasi ---
    if step == -1:
        msg_lower = last_message.lower().strip()
        
        # 1. Mulai: Lanjut, Siap, Ya, Gas, Mulai, Oke
        start_pattern = r"\b(lanjut|siap|ya|gas|mulai|oke|bisa|ok)\b"
        if re.search(start_pattern, msg_lower):
            reg_data["step"] = 0
            return {
                "messages": [AIMessage(content=f"Baik, mari kita mulai.\n\n{QUESTIONS[0]}")],
                "registration_data": reg_data
            }
            
        # 2. Batal: Gajadi, Batal, Cancel, Stop
        cancel_pattern = r"\b(gajadi|batal|cancel|enggak\s+jadi|tidak\s+jadi|ga\s+jadi|stop)\b"
        if re.search(cancel_pattern, msg_lower):
            return {
                "messages": [AIMessage(content="Sesi pendaftaran dibatalkan.")],
                "registration_data": None
            }
            
        # 3. Tunggu: Bentar, Tunggu, Siapkan
        wait_pattern = r"\b(bentar|tunggu|sebentar|nanti|siapkan|cari)\b"
        if re.search(wait_pattern, msg_lower):
            return {
                "messages": [AIMessage(content="Baik, silakan disiapkan dulu. Ketik *'Lanjut'* jika sudah siap.")],
                "registration_data": reg_data # Tetap di step -1
            }
            
        # 4. Tidak Dikenal
        return {
            "messages": [AIMessage(content="Mohon ketik *'Lanjut'* untuk memulai, atau *'Batal'* jika tidak jadi.")],
            "registration_data": reg_data
        }
    
    # Tangani "batal" (Global cancel untuk step lainnya)
    if "batal" in last_message.lower():
        return {
            "messages": [AIMessage(content="Sesi pendaftaran dibatalkan.")],
            "registration_data": None # Reset
        }

    # --- Logika Navigasi Mid-Stream ---
    msg_lower = last_message.lower().strip()
    
    # 1. Tangani "Kembali" / "Back"
    # Regex: \b(kembali|back|mundur|balik|sebelumnya|return|prev|previous|undo|salah\s+isi|salah\s+ketik|ulangi|repeat|ulangin)\b
    back_pattern = r"\b(kembali|back|mundur|balik|sebelumnya|return|prev|previous|undo|salah\s+isi|salah\s+ketik|ulangi|repeat|ulangin)\b"
    
    # Hanya trigger back jika pesan pendek (untuk menghindari false positives di alamat)
    if len(msg_lower.split()) < 5 and re.search(back_pattern, msg_lower):
        if step > 0:
            reg_data["step"] -= 1
            return {
                "messages": [AIMessage(content=f"Baik, mari kita ulangi.\n\n{QUESTIONS[reg_data['step']]}")],
                "registration_data": reg_data
            }
        else:
            return {
                "messages": [AIMessage(content="Ini adalah langkah pertama. Anda tidak bisa kembali lagi.")],
                "registration_data": reg_data
            }

    # 2. Tangani "Ganti [Field]" / "Change [Field]"
    # Keyword Aksi
    action_pattern = r"\b(ganti|ubah|rubah|edit|koreksi|revisi|perbaiki|tukar|change|update|fix|correct|modify|salah|benerin|betulin)\b"
    
    if re.search(action_pattern, msg_lower):
        target_step = None
        
        # Cek terhadap semua mapping field
        # Kita iterasi melalui FIELD_MAPPING untuk menemukan target
        for key, idx in FIELD_MAPPING.items():
            # Buat pola untuk nama field
            # misal \b(nama|name|identitas|siapa)\b
            # Tapi key FIELD_MAPPING adalah string sederhana. Kita butuh sinonim dari plan.
            # Mari definisikan map sinonim di sini untuk ketahanan
            
            field_synonyms = {
                0: r"\b(nama|name|identitas|siapa)\b",
                1: r"\b(nik|nomor\s+induk|ktp\s+number)\b",
                2: r"\b(alamat|domisili|tempat\s+tinggal|lokasi|address)\b",
                3: r"\b(pekerjaan|kerja|profesi|job|work|karir)\b",
                4: r"\b(email|surel|mail|e-mail)\b",
                5: r"\b(hp|no\s+hp|nomor\s+hp|wa|whatsapp|telp|telepon|phone|mobile)\b",
                6: r"\b(rincian|detail|isi|informasi|data|dokumen)\b",
                7: r"\b(tujuan|alasan|kegunaan|untuk\s+apa|keperluan)\b",
                8: r"\b(cara\s+peroleh|metode|bentuk|format|media)\b", # "cara" terlalu umum, harus spesifik
                9: r"\b(cara\s+dapat|ambil|kirim)\b",
                10: r"\b(ktp|kartu|foto\s+ktp|identitas)\b",
                11: r"\b(tor|term|reference|proposal|lampiran)\b"
            }
            
            if idx in field_synonyms:
                if re.search(field_synonyms[idx], msg_lower):
                    target_step = idx
                    break
        
        # Fallback untuk key generik di FIELD_MAPPING jika tidak cocok di atas
        if target_step is None:
             for key, idx in FIELD_MAPPING.items():
                 if key in msg_lower:
                     target_step = idx
                     break

        if target_step is not None:
            reg_data["step"] = target_step
            # Jika kita lompat, kita mungkin ingin set is_editing=True agar user kembali ke konfirmasi?
            # Atau biarkan mereka lanjut dari sana? 
            # "Ganti" menyiratkan koreksi. Jika mereka di step 5 dan bilang "ganti nama" (step 0),
            # mereka mungkin ingin memperbaiki nama lalu lompat kembali ke 5? 
            # Atau ulangi semuanya dari 0?
            # Alur standar: Jika mereka lompat balik, mereka ulangi dari sana.
            # Tapi jika mereka di Konfirmasi (step=len), mereka sedang mengedit.
            # Mari asumsikan ulangi dari sana untuk kesederhanaan, KECUALI mereka di konfirmasi.
            
            return {
                "messages": [AIMessage(content=f"Baik, silakan masukkan {KEYS[target_step].replace('_', ' ').title()} baru:")],
                "registration_data": reg_data
            }

    # --- Akhir Logika Navigasi ---
        
    # Logika validasi
    current_key = KEYS[step] if step < len(KEYS) else None
    
    if step < len(KEYS):
        is_valid, validated_content = validate_input(step, last_message)
        
        if not is_valid:
            return {"messages": [AIMessage(content=validated_content)]} # Ulangi pertanyaan dengan error
        
        # Proses upload file (step 10 dan 11)
        if step in [10, 11] and validated_content.startswith("upload:"):
            from app.chatbot.utils.file_handler import decode_base64_file, save_uploaded_file
            
            try:
                # Parse perintah upload
                _, file_type, filename, base64_data = validated_content.split(":", 3)
                
                # Decode base64
                file_bytes = decode_base64_file(base64_data)
                
                # Ambil user_id dari state
                user_id = state.get("user_id", "unknown")
                
                # Simpan file
                success, result = save_uploaded_file(file_bytes, user_id, file_type, filename)
                
                if not success:
                    # Validasi file gagal
                    return {"messages": [AIMessage(content=f"Error: {result}\nSilakan upload ulang atau ketik 'skip'.")]}
                
                # File berhasil disimpan, simpan path
                validated_content = result
                
            except Exception as e:
                return {"messages": [AIMessage(content=f"Error memproses file: {str(e)}\nSilakan upload ulang atau ketik 'skip'.")]}
            
        # Simpan data
        reg_data[current_key] = validated_content
        
        # Cek jika kita dalam mode editing
        if reg_data.get("is_editing"):
            # Kembali ke konfirmasi
            reg_data["step"] = len(KEYS) # Pergi ke konfirmasi
            reg_data["is_editing"] = False
            msg = format_confirmation(reg_data)
            return {
                "messages": [AIMessage(content=msg)],
                "registration_data": reg_data
            }
        else:
            # Alur normal
            reg_data["step"] += 1
        
        # Cek jika selesai
        if reg_data["step"] >= len(KEYS):
            # Tampilkan konfirmasi
            msg = format_confirmation(reg_data)
            return {
                "messages": [AIMessage(content=msg)],
                "registration_data": reg_data
            }
        else:
            # Pertanyaan selanjutnya
            return {
                "messages": [AIMessage(content=QUESTIONS[reg_data["step"]])],
                "registration_data": reg_data
            }
            
    elif step == len(KEYS):
        # Step Konfirmasi
        msg_lower = last_message.lower().strip()
        
        # Cek respons negatif dulu
        if "tidak" in msg_lower or "bukan" in msg_lower or "salah" in msg_lower or "ganti" in msg_lower:
             # Coba deteksi field untuk diedit
            target_step = None
            for key, idx in FIELD_MAPPING.items():
                if key in msg_lower:
                    target_step = idx
                    break
            
            if target_step is not None:
                # Field ditemukan, lompat ke sana
                reg_data["step"] = target_step
                reg_data["is_editing"] = True
                return {
                    "messages": [AIMessage(content=f"Baik, silakan masukkan {KEYS[target_step].replace('_', ' ').title()} baru:")],
                    "registration_data": reg_data
                }
            else:
                # Tanya user field mana
                reg_data["step"] = len(KEYS) + 1 # Step Pilihan Koreksi
                return {
                    "messages": [AIMessage(content="Bagian mana yang ingin diperbaiki? (Ketik: Nama, NIK, Alamat, Pekerjaan, Email, HP, Rincian, Tujuan, Cara Peroleh, Cara Dapat, KTP, atau TOR)")],
                    "registration_data": reg_data
                }

        # Cek respons positif
        # Gunakan cek batas kata atau list pencocokan tepat
        positive_keywords = ["ya", "benar", "sudah", "ok", "oke", "y", "betul", "siap"]
        is_positive = any(word in msg_lower.split() for word in positive_keywords)
        
        if is_positive:
            # Simpan ke Database
            from app.chatbot.utils.db_integration import save_registration_to_db
            from app.db.database import get_db
            
            # Ambil sesi database
            session_gen = get_db()
            db_session = next(session_gen)
            
            try:
                user_id = state.get("user_id", "unknown")
                success, result = save_registration_to_db(db_session, reg_data, user_id)
                
                if success:
                    reg_no = result
                    return {
                        "messages": [AIMessage(content=f"Terima kasih. Permohonan Anda telah berhasil didaftarkan.\nNomor Registrasi: {reg_no}\nSilakan simpan nomor ini.")],
                        "registration_data": None  # Reset
                    }
                else:
                    return {
                        "messages": [AIMessage(content=f"Maaf, terjadi kesalahan saat menyimpan data: {result}\nSilakan coba lagi nanti.")],
                        "registration_data": reg_data  # Simpan data untuk retry
                    }
            finally:
                db_session.close()
        else:
            # Respons ambigu saat konfirmasi
             return {
                "messages": [AIMessage(content="Mohon jawab 'Ya' jika data benar, atau 'Tidak' jika ingin memperbaiki.")],
                "registration_data": reg_data
            }

    elif step == len(KEYS) + 1:
        # Step Pilihan Koreksi
        msg_lower = last_message.lower().strip()
        
        target_step = None
        for key, idx in FIELD_MAPPING.items():
            if key in msg_lower:
                target_step = idx
                break
        
        if target_step is not None:
            # Field ditemukan, lompat ke sana
            reg_data["step"] = target_step
            reg_data["is_editing"] = True
            return {
                "messages": [AIMessage(content=f"Baik, silakan masukkan {KEYS[target_step].replace('_', ' ').title()} baru:")],
                "registration_data": reg_data
            }
        else:
            return {
                "messages": [AIMessage(content="Maaf, saya tidak mengenali kolom tersebut. Silakan ketik salah satu: Nama, NIK, Alamat, Pekerjaan, Email, HP, Rincian, Tujuan, Cara Peroleh, Cara Dapat, KTP, atau TOR.")],
                "registration_data": reg_data
            }
            
    return {"messages": [AIMessage(content="Terjadi kesalahan internal.")], "registration_data": None}
