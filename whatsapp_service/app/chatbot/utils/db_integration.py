"""
File: backend/app/chatbot/utils/db_integration.py
Deskripsi: Utilitas untuk integrasi database chatbot (menyimpan permohonan, generate nomor registrasi).
"""
from sqlmodel import Session
from app.models.permohonan import PermohonanInformasi, BerkasDokumen
from app.chatbot.state import RegistrationData
from datetime import datetime
import os
from pathlib import Path

def generate_registration_number(session: Session) -> str:
    """
    Menghasilkan nomor registrasi unik.
    Format: PPID-BJN-YYYY-NNNNN
    """
    # Ambil tahun saat ini
    year = datetime.now().year
    
    # Hitung registrasi yang ada untuk tahun ini
    count = session.query(PermohonanInformasi).filter(
        PermohonanInformasi.created_at >= datetime(year, 1, 1)
    ).count()
    
    # Generate nomor urut
    seq_number = str(count + 1).zfill(5)
    
    return f"PPID-BJN-{year}-{seq_number}"

def save_registration_to_db(session: Session, reg_data: RegistrationData, user_id: str) -> tuple[bool, str]:
    """
    Menyimpan data registrasi chatbot ke tabel permohonan_informasi.
    
    Args:
        session: Sesi database
        reg_data: Data registrasi dari chatbot
        user_id: Pengenal pengguna
    
    Returns:
        (sukses, nomor_registrasi atau pesan_error)
    """
    try:
        # Buat record PermohonanInformasi
        permohonan = PermohonanInformasi(
            nama_lengkap=reg_data.get("nama"),
            nik=reg_data.get("nik"),
            alamat=reg_data.get("alamat"),
            pekerjaan=reg_data.get("pekerjaan"),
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
        
        # Simpan lampiran file jika ada
        ktp_file = reg_data.get("ktp_file")
        tor_file = reg_data.get("tor_file")
        
        if ktp_file and ktp_file != "skip":
            _move_and_save_berkas(session, permohonan.id_permohonan, ktp_file, "KTP")
        
        if tor_file and tor_file != "skip":
            _move_and_save_berkas(session, permohonan.id_permohonan, tor_file, "Term of Reference")
        
        # Generate nomor registrasi setelah menyimpan
        reg_number = generate_registration_number(session)
        
        return True, reg_number
        
    except Exception as e:
        session.rollback()
        return False, f"Error menyimpan data: {str(e)}"

def _save_berkas(session: Session, id_permohonan: int, file_path: str, jenis_berkas: str):
    """Fungsi pembantu untuk menyimpan record file ke tabel BerkasDokumen."""
    try:
        path = Path(file_path)
        
        if not path.exists():
            print(f"Peringatan: File tidak ditemukan: {file_path}")
            return
        
        # Ambil info file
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
        print(f"Error menyimpan berkas: {e}")
    except Exception as e:
        print(f"Error menyimpan berkas: {e}")
        # Jangan gagalkan seluruh registrasi jika lampiran file gagal

def _move_and_save_berkas(session: Session, id_permohonan: int, src_path: str, jenis_berkas: str):
    """
    Memindahkan file dari staging ke folder permanen dan menyimpannya ke database.
    """
    try:
        source = Path(src_path)
        if not source.exists():
            print(f"Peringatan: File sumber tidak ditemukan: {src_path}")
            return

        # Tentukan folder tujuan: uploads/applications/{id_permohonan}
        # Gunakan env var UPLOAD_DIR yang sama dengan permohonan.py (default: uploads)
        upload_root = Path(os.getenv("UPLOAD_DIR", "uploads"))
        dest_dir = upload_root / "applications" / str(id_permohonan)
        dest_dir.mkdir(parents=True, exist_ok=True)

        # File sudah memiliki nama standar dari file_handler.py ({type}_{uuid}_{name})
        # Kita bisa langsung memindahkannya atau merename ulang jika perlu.
        # Karena sudah standar, move saja.
        dest_path = dest_dir / source.name
        
        # Pindahkan file (shutil.move menangani lintas filesystem jika perlu, tapi os.rename lebih atomik di satu fs)
        import shutil
        shutil.move(str(source), str(dest_path))
        
        # Ambil info file dari file yang BARU dipindahkan
        file_size = dest_path.stat().st_size
        mime_type = _get_mime_type(dest_path.suffix)
        
        berkas = BerkasDokumen(
            id_permohonan=id_permohonan,
            jenis_berkas="ktp" if jenis_berkas == "KTP" else "tor", # Normalisasi user input "Term of Reference" -> "tor"
            nama_file_asli=source.name, # Use filename as display name for now
            path_file=str(dest_path), # Simpan path absolut di DB (sesuai practice yang ada)
            tipe_mime=mime_type,
            ukuran_file=file_size
        )
        
        session.add(berkas)
        session.commit()
        
    except Exception as e:
        print(f"Error memindahkan/menyimpan berkas: {e}")
        # Log error tapi biarkan registrasi sukses

def _get_mime_type(extension: str) -> str:
    """Mendapatkan tipe MIME dari ekstensi file."""
    mime_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.pdf': 'application/pdf',
        '.doc': 'application/msword',
        '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }
    return mime_types.get(extension.lower(), 'application/octet-stream')
