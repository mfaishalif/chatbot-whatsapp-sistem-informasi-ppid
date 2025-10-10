"""
File: backend/app/api/deps.py
Deskripsi: Dependency injection untuk FastAPI (misal: mendapatkan user saat ini).
"""
from typing import Annotated

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlmodel import Session

from app.core.config import settings
from app.crud.user import get_user_by_username
from app.db.database import get_db
from app.models.user import User
from app.schemas.user import TokenData

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl="/api/token",
    auto_error=False
)


def get_current_user(
    session: Annotated[Session, Depends(get_db)],
    request: Request,
    token: Annotated[str, Depends(reusable_oauth2)] = None
) -> User:
    """
    Dependency untuk mendapatkan user yang sedang login berdasarkan token JWT.
    Mendukung token dari Header Authorization (Bearer) atau Cookie (access_token).
    """
    # Jika token tidak ada di header (OAuth2PasswordBearer), cek cookie
    if not token:
        token_cookie = request.cookies.get("access_token")
        # print(f"DEBUG: Received cookies: {request.cookies}")
        # print(f"DEBUG: Token from cookie: {token_cookie}")
        if token_cookie:
             # Format Cookie: "Bearer <token>"
             if token_cookie.startswith("Bearer "):
                 token = token_cookie.split(" ")[1]
             else:
                 token = token_cookie
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Kredensial tidak valid",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    if not token:
        raise credentials_exception
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = get_user_by_username(session=session, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user
