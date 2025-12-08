"""
File: backend/app/api/auth.py
Deskripsi: Endpoint untuk autentikasi pengguna (Login, Logout, Token).
"""
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.crud.user import get_user_by_username
from app.db.database import get_db
from app.models.user import User
from app.schemas.user import Token, UserLogin, UserRead

router = APIRouter()

@router.post("/token")
def login_access_token(
    response: Response,
    session: Annotated[Session, Depends(get_db)],
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
):
    """
    Login menggunakan OAuth2 Password Request Form (untuk Swagger UI).
    """
    user = get_user_by_username(session=session, username=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau password salah",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=user.username, expires_delta=access_token_expires
    )
    
    # Set Cookie HttpOnly (Aman dari XSS)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        secure=False, # Set ke True jika di Production (HTTPS)
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    
    return {"message": "Login berhasil"}

@router.post("/login")
def login(
    response: Response,
    session: Annotated[Session, Depends(get_db)],
    user_in: UserLogin
):
    """
    Login menggunakan JSON Body (untuk Frontend React).
    """
    user = get_user_by_username(session=session, username=user_in.username)
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau password salah",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=user.username, expires_delta=access_token_expires
    )
    
    # Set Cookie HttpOnly
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        secure=False, # Set ke True jika di Production (HTTPS)
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    
    return {"message": "Login berhasil"}

@router.post("/logout")
def logout(response: Response):
    """
    Logout pengguna dengan menghapus cookie access_token.
    """
    response.delete_cookie("access_token")
    return {"message": "Logout berhasil"}

@router.get("/me", response_model=UserRead)
def read_users_me(
    current_user: Annotated[User, Depends(get_current_user)]
):
    """
    Mendapatkan data pengguna yang sedang login.
    """
    return current_user
