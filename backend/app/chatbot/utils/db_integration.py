from sqlmodel import Session
from app.models.permohonan import PermohonanInformasi, BerkasDokumen
from app.chatbot.state import RegistrationData
from datetime import datetime
import os
from pathlib import Path

def generate_registration_number(session: Session) -> str:
    """
    Generate unique registration number.
    Format: PPID-BJN-YYYY-NNNNN
    """
    # Get current year
    year = datetime.now().year
    
    # Count existing registrations for this year
    count = session.query(PermohonanInformasi).filter(
        PermohonanInformasi.created_at >= datetime(year, 1, 1)
    ).count()
    
    # Generate sequential number
    seq_number = str(count + 1).zfill(5)
    
    return f"PPID-BJN-{year}-{seq_number}"

def save_registration_to_db(session: Session, reg_data: RegistrationData, user_id: str) -> tuple[bool, str]:
    """
    Save chatbot registration data to permohonan_informasi table.
    
    Args:
        session: Database session
        reg_data: Registration data from chatbot
        user_id: User identifier
    
    Returns:
        (success, registration_number or error_message)
    """
    try:
        # Create PermohonanInformasi record
        permohonan = PermohonanInformasi(
            nama_lengkap=reg_data.get("nama"),
            nik=reg_data.get("nik"),
            alamat=reg_data.get("alamat"),
            pekerjaan="Tidak disebutkan",  # Not collected in chatbot flow
            no_telpon=reg_data.get("no_hp"),
            email=reg_data.get("email"),
            rincian_informasi=reg_data.get("rincian_informasi"),
            tujuan_penggunaan=reg_data.get("tujuan_penggunaan"),
            cara_memperoleh=reg_data.get("cara_memperoleh"),
            cara_mendapatkan_salinan=reg_data.get("cara_mendapat"),
            status_permohonan="pending"
        )
        
        session.add(permohonan)
        session.commit()
        session.refresh(permohonan)
        
        # Save file attachments if present
        ktp_file = reg_data.get("ktp_file")
        tor_file = reg_data.get("tor_file")
        
        if ktp_file and ktp_file != "skip":
            _save_berkas(session, permohonan.id_permohonan, ktp_file, "KTP")
        
        if tor_file and tor_file != "skip":
            _save_berkas(session, permohonan.id_permohonan, tor_file, "Term of Reference")
        
        # Generate registration number after saving
        reg_number = generate_registration_number(session)
        
        return True, reg_number
        
    except Exception as e:
        session.rollback()
        return False, f"Error menyimpan data: {str(e)}"

def _save_berkas(session: Session, id_permohonan: int, file_path: str, jenis_berkas: str):
    """Helper to save file record to BerkasDokumen table."""
    try:
        path = Path(file_path)
        
        if not path.exists():
            print(f"Warning: File not found: {file_path}")
            return
        
        # Get file info
        file_size = path.stat().st_size
        mime_type = _get_mime_type(path.suffix)
        
        berkas = BerkasDokumen(
            id_permohonan=id_permohonan,
            jenis_berkas=jenis_berkas,
            nama_file_asli=path.name,
            path_file=str(file_path),
            tipe_mime=mime_type,
            ukuran_file=file_size
        )
        
        session.add(berkas)
        session.commit()
        
    except Exception as e:
        print(f"Error saving berkas: {e}")
        # Don't fail the whole registration if file attachment fails

def _get_mime_type(extension: str) -> str:
    """Get MIME type from file extension."""
    mime_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.pdf': 'application/pdf',
        '.doc': 'application/msword',
        '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }
    return mime_types.get(extension.lower(), 'application/octet-stream')
