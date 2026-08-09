from typing import Optional

from pydantic import BaseModel, EmailStr

class LoginRequest(BaseModel):
    username: str
    password: str
    
class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = None


class MFASetupRequest(BaseModel):
    email: EmailStr


class MFAChallengeResponse(BaseModel):
    message: str
    requires_mfa: bool