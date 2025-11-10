from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.db.database import get_db
from app.schemas.user import UserLogin
from app.crud.user import get_user_by_username, verify_password

router = APIRouter()

@router.post("/login")
def login(
    *, 
    session: Session = Depends(get_db), 
    user_in: UserLogin
):
    user = get_user_by_username(session=session, username=user_in.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    if not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    # In a real app, you would create and return a JWT token here
    return {"message": "Login successful"}
