"""
File: backend/app/chatbot/utils/file_handler.py
Deskripsi: Utilitas untuk menangani upload file (validasi, penyimpanan, decoding).
"""
import os
import uuid
import base64
from typing import Tuple, Optional
from pathlib import Path

# Batas ukuran file (dalam bytes)
MAX_KTP_SIZE = 2 * 1024 * 1024  # 2MB
MAX_TOR_SIZE = 5 * 1024 * 1024  # 5MB

# Ekstensi file yang diizinkan
KTP_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.pdf'}
TOR_EXTENSIONS = {'.pdf', '.doc', '.docx'}

# Direktori dasar upload
UPLOAD_DIR = Path("uploads/staging")

def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
    """Memeriksa apakah file memiliki ekstensi yang diizinkan."""
    ext = Path(filename).suffix.lower()
    return ext in allowed_extensions

def validate_file_size(file_data: bytes, max_size: int) -> bool:
    """Memeriksa apakah ukuran file dalam batas yang ditentukan."""
    return len(file_data) <= max_size

def validate_file(file_data: bytes, filename: str, file_type: str) -> Tuple[bool, str]:
    """
    Memvalidasi file yang diupload.
    
    Args:
        file_data: Konten file sebagai bytes
        filename: Nama file asli
        file_type: 'ktp' atau 'tor'
    
    Returns:
        (is_valid, pesan_error)
    """
    # Cek tipe file
    if file_type == 'ktp':
        allowed_ext = KTP_EXTENSIONS
        max_size = MAX_KTP_SIZE
        max_size_str = "2MB"
    elif file_type == 'tor':
        allowed_ext = TOR_EXTENSIONS
        max_size = MAX_TOR_SIZE
        max_size_str = "5MB"
    else:
        return False, "Tipe file tidak valid"
    
    # Validasi ekstensi
    if not validate_file_extension(filename, allowed_ext):
        ext_list = ', '.join(allowed_ext)
        return False, f"Format file tidak didukung. Gunakan: {ext_list}"
    
    # Validasi ukuran
    if not validate_file_size(file_data, max_size):
        actual_size_mb = len(file_data) / (1024 * 1024)
        return False, f"Ukuran file terlalu besar ({actual_size_mb:.1f}MB). Maksimal {max_size_str}"
    
    return True, ""

def generate_filename(user_id: str, file_type: str, original_filename: str) -> str:
    """
    Menghasilkan nama file unik untuk penyimpanan.
    
    Format: {user_id}_{file_type}_{uuid}.{ext}
    """
    # Standarisasi Project: {file_type}_{uuid}_{original_filename}
    # User ID tidak perlu di filename karena sudah ada di folder parent (saat staging) atau folder ID (saat final)
    unique_id = str(uuid.uuid4())[:8]
    # Sanitasi filename agar aman (ganti spasi dengan underscore, alphanumeric only)
    safe_filename = "".join([c if c.isalnum() or c in "._-" else "_" for c in original_filename])
    return f"{file_type}_{unique_id}_{safe_filename}"

def save_uploaded_file(file_data: bytes, user_id: str, file_type: str, filename: str) -> Tuple[bool, str]:
    """
    Menyimpan file yang diupload ke disk.
    
    Args:
        file_data: Konten file sebagai bytes
        user_id: Pengenal pengguna
        file_type: 'ktp' atau 'tor'
        filename: Nama file asli
    
    Returns:
        (sukses, path_file atau pesan_error)
    """
    try:
        # Validasi dulu
        is_valid, error_msg = validate_file(file_data, filename, file_type)
        if not is_valid:
            return False, error_msg
        
        # Buat direktori user
        user_dir = UPLOAD_DIR / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate nama file unik
        new_filename = generate_filename(user_id, file_type, filename)
        file_path = user_dir / new_filename
        
        # Simpan file
        with open(file_path, 'wb') as f:
            f.write(file_data)
        
        # Kembalikan path relatif
        return True, str(file_path)
        
    except Exception as e:
        return False, f"Error menyimpan file: {str(e)}"

def decode_base64_file(base64_data: str) -> bytes:
    """Mendecode string base64 menjadi bytes."""
    try:
        # Hapus prefix data URL jika ada
        if ',' in base64_data:
            base64_data = base64_data.split(',')[1]
        return base64.b64decode(base64_data)
    except Exception as e:
        raise ValueError(f"Data base64 tidak valid: {e}")

def get_file_info(file_path: str) -> Optional[dict]:
    """Mendapatkan informasi tentang file yang diupload."""
    path = Path(file_path)
    if not path.exists():
        return None
    
    return {
        "filename": path.name,
        "size": path.stat().st_size,
        "size_mb": path.stat().st_size / (1024 * 1024),
        "path": str(path)
    }
