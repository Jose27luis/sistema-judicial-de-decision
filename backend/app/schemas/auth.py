from pydantic import BaseModel, EmailStr
from typing import Optional


# Schema para login
class LoginRequest(BaseModel):
    username: str
    password: str


# Schema para token
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Schema para datos del token
class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[str] = None
