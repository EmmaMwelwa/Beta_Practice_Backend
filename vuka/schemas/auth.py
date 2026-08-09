from typing import Optional
from pydantic import BaseModel, EmailStr


class UserRegisterInput(BaseModel):
    email: EmailStr
    username: Optional[str] = None
    password: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class UserResponse(BaseModel):
    user_id: int
    email: str
    username: Optional[str] = None
    user_type: str
    is_active: bool

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str