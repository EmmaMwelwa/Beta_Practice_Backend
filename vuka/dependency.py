import os
from urllib.parse import urlparse
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from vuka.database import get_db
from vuka.models.registration import Registration

SECRET_KEY = os.getenv("JWT_SECRET_KEY") or os.getenv("SECRET_KEY") or "change_me_in_production"
ALGORITHM = os.getenv("ALGORITHM", "HS256")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/registration/login")

TRUSTED_MEDIA_DOMAINS = {
   "tiktok.com", "://tiktok.com",
   "youtube.com", "://youtube.com", "youtu.be",
   "instagram.com", "://instagram.com",
}

def get_current_user(
   token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> Registration:
   credentials_exception = HTTPException(
       status_code=status.HTTP_401_UNAUTHORIZED,
       detail="Could not validate credentials",
       headers={"WWW-Authenticate": "Bearer"},
   )
   try:
       payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
       user_id = payload.get("sub")
       if user_id is None:
           raise credentials_exception
   except jwt.exceptions.PyJWTError:
       raise credentials_exception
       
       user = db.get(Registration, int(user_id))
   if user is None:
       raise credentials_exception
   if not user.is_active:
       raise credentials_exception
   return user

def require_admin(current_user: Registration = Depends(get_current_user)) -> Registration:
   if current_user.user_type != "admin":
       raise HTTPException(
           status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required"
       )
   return current_user

def assert_owner(resource_user_id: int, current_user: Registration) -> None:
   if resource_user_id != current_user.user_id and current_user.user_type != "admin":
       raise HTTPException(
           status_code=status.HTTP_403_FORBIDDEN,
           detail="Not authorized to access this resource",
       )

def assert_trusted_url(url: str) -> None:
   host = urlparse(url).netloc.lower()
   if host not in TRUSTED_MEDIA_DOMAINS:
       raise HTTPException(
           status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
           detail=f"'{host}' is not a verified/trusted content source",
       )

def assert_https(url: str) -> None:
   if urlparse(url).scheme != "https":
       raise HTTPException(
           status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
           detail="Only HTTPS URLs are permitted",
       )
