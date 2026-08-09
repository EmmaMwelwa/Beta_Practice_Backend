from pydantic import BaseModel, EmailStr
from typing import Literal, Optional


class RegistrationBase(BaseModel):
   first_name: str
   last_name: str
   username: str
   email: EmailStr
   pass_hash: str
   preferred_language: Optional[str] = None
   country: Optional[str] = None


class RegistrationCreate(RegistrationBase):
   pass


class RegistrationUpdate(BaseModel):
   first_name: Optional[str] = None
   last_name: Optional[str] = None
   username: Optional[str] = None
   email: Optional[EmailStr] = None
   preferred_language: Optional[str] = None
   country: Optional[str] = None
   user_type: Optional[Literal["user", "admin"]] = None


class RegistrationSelfUpdate(BaseModel):
   first_name: Optional[str] = None
   last_name: Optional[str] = None
   username: Optional[str] = None
   email: Optional[EmailStr] = None
   preferred_language: Optional[str] = None
   country: Optional[str] = None


class RegistrationResponse(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    preferred_language: Optional[str] = None
    country: Optional[str] = None
    is_active: bool
    user_type: str

    class Config:
        from_attributes = True