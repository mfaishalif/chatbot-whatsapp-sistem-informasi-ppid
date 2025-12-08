"""
File: backend/app/crud/user.py
Deskripsi: Operasi CRUD untuk pengguna.
"""
from sqlmodel import Session, select

from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate

def get_user_by_username(session: Session, *, username: str) -> User | None:
    """Mendapatkan pengguna berdasarkan username."""
    return session.exec(select(User).where(User.username == username)).first()

def create_user(session: Session, *, user_in: UserCreate) -> User:
    """Membuat pengguna baru dengan password yang di-hash."""
    hashed_password = get_password_hash(user_in.password)
    db_user = User(username=user_in.username, hashed_password=hashed_password)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

