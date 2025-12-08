"""
File: backend/app/schemas/user.py
Deskripsi: Skema Pydantic untuk validasi data pengguna dan token.
"""
from sqlmodel import SQLModel

class UserCreate(SQLModel):
    """Skema untuk pembuatan pengguna baru."""
    username: str
    password: str

class UserLogin(SQLModel):
    """Skema untuk login pengguna."""
    username: str
    password: str

class UserRead(SQLModel):
    """Skema untuk membaca data pengguna (tanpa password)."""
    id: int
    username: str

class Token(SQLModel):
    """Skema untuk respons token akses."""
    access_token: str
    token_type: str

class TokenData(SQLModel):
    """Skema untuk data yang diekstrak dari token."""
    username: str | None = None

