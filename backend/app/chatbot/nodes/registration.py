import re
from app.chatbot.state import ChatState, RegistrationData
from langchain_core.messages import AIMessage

QUESTIONS = [
    "Silakan ketik Nama Lengkap Anda (sesuai KTP):",
    "Silakan ketik NIK Anda (16 digit angka):",
    "Silakan ketik Alamat lengkap Anda:",
    "Silakan ketik Email aktif Anda:",
    "Silakan ketik Nomor HP/WhatsApp aktif Anda:",
    "Rincian Informasi apa yang Anda butuhkan?",
    "Apa tujuan penggunaan informasi tersebut?",
    "Bagaimana cara Anda ingin memperoleh informasi? (Ketik 'Melihat' atau 'Salinan')",
    "Bagaimana cara Anda ingin mendapatkan salinan? (Ketik 'Langsung' atau 'Email')",
    "Upload KTP (Ketik 'upload:ktp:namafile.jpg:base64data' atau 'skip' jika tidak bisa upload via chat)",
    "Upload Term of Reference - Opsional (Ketik 'upload:tor:namafile.pdf:base64data' atau 'skip')",
    "Konfirmasi" # Special step
]

KEYS = [
    "nama", "nik", "alamat", "email", "no_hp", 
    "rincian_informasi", "tujuan_penggunaan", 
    "cara_memperoleh", "cara_mendapat",
    "ktp_file", "tor_file"
]

def validate_input(step: int, content: str) -> tuple[bool, str]:
    """
    Validate input based on step.
    Returns (is_valid, error_message)
    """
    content = content.strip()
    
    if step == 1: # NIK
        if not content.isdigit() or len(content) != 16:
            return False, "NIK harus berupa 16 digit angka. Silakan coba lagi."
            
    elif step == 3: # Email
        if "@" not in content or "." not in content:
            return False, "Format email tidak valid. Silakan coba lagi."
            
    elif step == 4: # No HP
        if not content.isdigit() or len(content) < 10:
            return False, "Nomor HP harus berupa angka dan valid. Silakan coba lagi."
            
    elif step == 7: # Cara Memperoleh
        if "lihat" in content.lower():
            return True, "Melihat"
        elif "salinan" in content.lower():
            return True, "Mendapatkan Salinan"
        else:
            return False, "Mohon pilih 'Melihat' atau 'Salinan'."
            
    elif step == 8: # Cara Mendapat
        if "langsung" in content.lower():
            return True, "Mengambil Langsung"
        elif "email" in content.lower():
            return True, "Email"
        else:
            return False, "Mohon pilih 'Langsung' atau 'Email'."
    elif step == 9: # KTP Upload
        # Format: upload:ktp:filename.jpg:base64data
        # Or: skip
        if content.lower().strip() == "skip":
            return True, "skip"
        
        if content.startswith("upload:"):
            parts = content.split(":", 3)
            if len(parts) != 4:
                return False, "Format upload salah. Gunakan: upload:ktp:namafile.jpg:base64data"
            
            _, file_type, filename, base64_data = parts
            
            if file_type != "ktp":
                return False, "Tipe file harus 'ktp'"
            
            # We'll processthe file in the main logic
            return True, content
        else:
            return False, "Mohon upload file dengan format: upload:ktp:namafile.jpg:base64data atau ketik 'skip'"
            
    elif step == 10: # TOR Upload (Optional)
        # Always allow skip for optional field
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
        f"4. Email: {data.get('email')}\n"
        f"5. No HP: {data.get('no_hp')}\n"
        f"6. Rincian: {data.get('rincian_informasi')}\n"
        f"7. Tujuan: {data.get('tujuan_penggunaan')}\n"
        f"8. Cara Memperoleh: {data.get('cara_memperoleh')}\n"
        f"9. Cara Mendapat: {data.get('cara_mendapat')}\n"
        f"10. KTP: {ktp_status}\n"
        f"11. Term of Reference: {tor_status}\n\n"
        "Apakah data tersebut sudah benar? (Ya/Tidak)"
    )

def registration_node(state: ChatState) -> dict:
    """
    Handle registration intents and flow.
    """
    intent = state.get("intent")
    messages = state['messages']
    last_message = messages[-1].content
    
    # Handle specific intents (Manual/Pandu)
    if intent == "registrasi_manual":
        return {"messages": [AIMessage(content="Baik, untuk pendaftaran manual, silakan kunjungi: https://ppid.bojonegorokab.go.id/form-permohonan/")]}
    
    # Initialize data if not present
    reg_data = state.get("registration_data")
    if not reg_data:
        # Start flow
        reg_data = {
            "nama": None, "nik": None, "alamat": None, "email": None, "no_hp": None,
            "rincian_informasi": None, "tujuan_penggunaan": None, 
            "cara_memperoleh": None, "cara_mendapat": None,
            "ktp_file": None, "tor_file": None,
            "step": 0
        }
        # If intent was just "registrasi_umum", ask for preference first?
        # For simplicity, if they chose "registrasi_pandu" or we routed here, we start.
        # But if "registrasi_umum", we might want to ask preference. 
        # Let's assume we default to asking preference if step is 0 and intent is umum.
        
        if intent == "registrasi_umum":
             return {
                 "messages": [AIMessage(content="Apakah Anda ingin mengisi formulir online secara manual atau ingin saya pandu melalui chat ini?")],
                 # We don't set registration_data yet, waiting for user choice
             }
        
        # If registrasi_pandu, start immediately
        return {
            "messages": [AIMessage(content=f"Baik, mari kita mulai pendaftaran.\n\n{QUESTIONS[0]}")],
            "registration_data": reg_data
        }

    # Process active flow
    step = reg_data["step"]
    
    # Handle "batal"
    if "batal" in last_message.lower():
        return {
            "messages": [AIMessage(content="Sesi pendaftaran dibatalkan.")],
            "registration_data": None # Reset
        }
        
    # Validation logic
    current_key = KEYS[step] if step < len(KEYS) else None
    
    if step < len(KEYS):
        is_valid, validated_content = validate_input(step, last_message)
        
        if not is_valid:
            return {"messages": [AIMessage(content=validated_content)]} # Repeat question with error
        
        # Process file uploads (steps 9 and 10)
        if step in [9, 10] and validated_content.startswith("upload:"):
            from app.chatbot.utils.file_handler import decode_base64_file, save_uploaded_file
            
            try:
                # Parse upload command
                _, file_type, filename, base64_data = validated_content.split(":", 3)
                
                # Decode base64
                file_bytes = decode_base64_file(base64_data)
                
                # Get user_id from state
                user_id = state.get("user_id", "unknown")
                
                # Save file
                success, result = save_uploaded_file(file_bytes, user_id, file_type, filename)
                
                if not success:
                    # File validation failed
                    return {"messages": [AIMessage(content=f"Error: {result}\nSilakan upload ulang atau ketik 'skip'.")]}
                
                # File saved successfully, store the path
                validated_content = result
                
            except Exception as e:
                return {"messages": [AIMessage(content=f"Error memproses file: {str(e)}\nSilakan upload ulang atau ketik 'skip'.")]}
            
        # Save data
        reg_data[current_key] = validated_content
        reg_data["step"] += 1
        
        # Check if finished
        if reg_data["step"] >= len(KEYS):
            # Show confirmation
            msg = format_confirmation(reg_data)
            return {
                "messages": [AIMessage(content=msg)],
                "registration_data": reg_data
            }
        else:
            # Next question
            return {
                "messages": [AIMessage(content=QUESTIONS[reg_data["step"]])],
                "registration_data": reg_data
            }
            
    else:
        # Confirmation step
        if "ya" in last_message.lower() or "benar" in last_message.lower():
            # Save to Database
            from app.chatbot.utils.db_integration import save_registration_to_db
            from app.db.database import get_db
            
            # Get database session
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
                        "registration_data": reg_data  # Keep data for retry
                    }
            finally:
                db_session.close()
        else:
            # Correction logic (Simple reset for now, or ask what to fix)
            return {
                "messages": [AIMessage(content="Baik, mari kita ulangi. " + QUESTIONS[0])],
                "registration_data": {**reg_data, "step": 0} # Reset step
            }
