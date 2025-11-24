from sqlmodel import SQLModel

class UserCreate(SQLModel):
    username: str
    password: str

class UserLogin(SQLModel):
    username: str
    password: str

class UserRead(SQLModel):
    id: int
    username: str

class Token(SQLModel):

    access_token: str
    token_type: str

class TokenData(SQLModel):
    username: str | None = None

