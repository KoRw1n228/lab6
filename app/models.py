from pydantic import BaseModel, EmailStr
from typing import Optional, List

class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class BookCreate(BaseModel):
    title: str
    author: str
    year: Optional[int] = None

class BookResponse(BaseModel):
    id: str
    title: str
    author: str
    year: Optional[int] = None