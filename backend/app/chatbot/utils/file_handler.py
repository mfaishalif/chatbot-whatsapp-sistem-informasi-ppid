import os
import uuid
import base64
from typing import Tuple, Optional
from pathlib import Path

# File size limits (in bytes)
MAX_KTP_SIZE = 2 * 1024 * 1024  # 2MB
MAX_TOR_SIZE = 5 * 1024 * 1024  # 5MB

# Allowed file extensions
KTP_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.pdf'}
TOR_EXTENSIONS = {'.pdf', '.doc', '.docx'}

# Upload base directory
UPLOAD_DIR = Path("uploads/registrations")

def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
    """Check if file has allowed extension."""
    ext = Path(filename).suffix.lower()
    return ext in allowed_extensions

def validate_file_size(file_data: bytes, max_size: int) -> bool:
    """Check if file size is within limit."""
    return len(file_data) <= max_size

def validate_file(file_data: bytes, filename: str, file_type: str) -> Tuple[bool, str]:
    """
    Validate uploaded file.
    
    Args:
        file_data: File content as bytes
        filename: Original filename
        file_type: 'ktp' or 'tor'
    
    Returns:
        (is_valid, error_message)
    """
    # Check file type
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
    
    # Validate extension
    if not validate_file_extension(filename, allowed_ext):
        ext_list = ', '.join(allowed_ext)
        return False, f"Format file tidak didukung. Gunakan: {ext_list}"
    
    # Validate size
    if not validate_file_size(file_data, max_size):
        actual_size_mb = len(file_data) / (1024 * 1024)
        return False, f"Ukuran file terlalu besar ({actual_size_mb:.1f}MB). Maksimal {max_size_str}"
    
    return True, ""

def generate_filename(user_id: str, file_type: str, original_filename: str) -> str:
    """
    Generate unique filename for storage.
    
    Format: {user_id}_{file_type}_{uuid}.{ext}
    """
    ext = Path(original_filename).suffix.lower()
    unique_id = str(uuid.uuid4())[:8]
    return f"{user_id}_{file_type}_{unique_id}{ext}"

def save_uploaded_file(file_data: bytes, user_id: str, file_type: str, filename: str) -> Tuple[bool, str]:
    """
    Save uploaded file to disk.
    
    Args:
        file_data: File content as bytes
        user_id: User identifier
        file_type: 'ktp' or 'tor'
        filename: Original filename
    
    Returns:
        (success, file_path or error_message)
    """
    try:
        # Validate first
        is_valid, error_msg = validate_file(file_data, filename, file_type)
        if not is_valid:
            return False, error_msg
        
        # Create user directory
        user_dir = UPLOAD_DIR / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        new_filename = generate_filename(user_id, file_type, filename)
        file_path = user_dir / new_filename
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_data)
        
        # Return relative path
        return True, str(file_path)
        
    except Exception as e:
        return False, f"Error menyimpan file: {str(e)}"

def decode_base64_file(base64_data: str) -> bytes:
    """Decode base64 string to bytes."""
    try:
        # Remove data URL prefix if present
        if ',' in base64_data:
            base64_data = base64_data.split(',')[1]
        return base64.b64decode(base64_data)
    except Exception as e:
        raise ValueError(f"Invalid base64 data: {e}")

def get_file_info(file_path: str) -> Optional[dict]:
    """Get information about uploaded file."""
    path = Path(file_path)
    if not path.exists():
        return None
    
    return {
        "filename": path.name,
        "size": path.stat().st_size,
        "size_mb": path.stat().st_size / (1024 * 1024),
        "path": str(path)
    }
