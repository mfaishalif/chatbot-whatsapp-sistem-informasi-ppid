"""
File: backend/app/chatbot/nodes/status_check.py
Deskripsi: Node untuk mengecek status permohonan informasi.
Mendukung pencarian berdasarkan ID Tiket atau Nomor HP.
"""
import re
from langchain_core.messages import AIMessage
from sqlmodel import select
from app.chatbot.state import ChatState
from app.db.database import get_db
from app.models.permohonan import PermohonanInformasi

def status_check_node(state: ChatState) -> dict:
    """
    Mengecek status permohonan terakhir pengguna.
    Mendukung pencarian berdasarkan ID Tiket (misal: "01/PPID/VI/2025") atau Nomor HP.
    """
    user_phone = state.get("user_id") # Nomor HP
    messages = state.get("messages", [])
    last_message = messages[-1].content if messages else ""
    
    # Coba ekstrak ID Tiket
    # Pola yang didukung:
    # 1. Standar: 01/PPID/VI/2025
    # 2. Spasi: 01 / PPID / ...
    # 3. Strip: 01-PPID-...
    # 4. Sederhana: #01 (jika konteks menyiratkan tiket)
    # 5. Kontekstual: "tiket 01", "nomor 01"
    
    # Regex Kuat untuk ekstraksi ID
    # Mencari digit diikuti oleh /PPID atau -PPID
    # ATAU mencari "tiket/nomor" diikuti oleh digit
    
    ticket_id_match = None
    
    # Pola A: Format Standar/Longgar (misal 123/PPID atau 123-PPID)
    match_a = re.search(r"(\d+)\s*[/-]\s*PPID", last_message, re.IGNORECASE)
    if match_a:
        ticket_id_match = match_a
        
    # Pola B: Penyebutan eksplisit (misal "tiket 123", "nomor 123", "#123")
    if not ticket_id_match:
        match_b = re.search(r"(?:tiket|ticket|nomor|no|#)\s*[:.]?\s*(\d+)", last_message, re.IGNORECASE)
        if match_b:
            ticket_id_match = match_b
    
    with next(get_db()) as session:
        latest = None
        
        if ticket_id_match:
            # Cari berdasarkan ID
            permohonan_id = int(ticket_id_match.group(1))
            latest = session.get(PermohonanInformasi, permohonan_id)
            
            if not latest:
                return {"messages": [AIMessage(content=f"Maaf, tiket dengan ID {permohonan_id} tidak ditemukan.")]}
        
        elif user_phone:
            # Cari berdasarkan HP
            statement = select(PermohonanInformasi).where(PermohonanInformasi.no_telpon == user_phone).order_by(PermohonanInformasi.created_at.desc())
            results = session.exec(statement).all()
            if results:
                latest = results[0]
        
        if not latest:
             return {"messages": [AIMessage(content="Belum ada data permohonan informasi yang terdaftar dengan nomor WhatsApp ini (atau format tiket salah).")]}
            
        # Format ID tiket (sesuai logika API)
        ticket_id = f"0{latest.id_permohonan}/PPID/VI/2025"
        
        msg = (
            f"📄 *Status Permohonan Informasi*\n\n"
            f"No. Tiket: {ticket_id}\n"
            f"Tanggal: {latest.created_at.strftime('%d-%m-%Y')}\n"
            f"Status: *{latest.status_permohonan.upper()}*\n\n"
        )
        
        if latest.status_permohonan == "pending":
            msg += "Permohonan Anda sedang dalam antrian verifikasi petugas."
        elif latest.status_permohonan == "diproses":
            msg += "Permohonan Anda sedang ditindaklanjuti oleh tim PPID."
        elif latest.status_permohonan == "selesai":
            msg += "Permohonan Anda telah selesai. Silakan cek email atau ambil salinan sesuai permintaan."
        elif latest.status_permohonan == "ditolak":
            msg += "Mohon maaf, permohonan Anda tidak dapat kami penuhi. Silakan hubungi petugas untuk detail lebih lanjut."
            
        return {"messages": [AIMessage(content=msg)]}
