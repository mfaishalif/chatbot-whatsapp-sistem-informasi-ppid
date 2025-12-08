"""
File: backend/app/models/user.py
Deskripsi: Model database untuk pengguna.
"""
from typing import Optional
from sqlmodel import Field, SQLModel

class User(SQLModel, table=True):
    """Tabel untuk menyimpan data pengguna (admin)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    hashed_password: str
