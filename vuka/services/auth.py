import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status

from vuka.models.authsecurity import LoginAttempt, TokenBlacklist
from vuka.models.registration import Registration
from vuka.repositories.auth import AuthRepository
from vuka.schemas.auth import UserRegisterInput

SECRET_KEY = os.getenv("JWT_SECRET_KEY") or os.getenv("SECRET_KEY") or "change_me_in_production"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
ALGORITHM = os.getenv("ALGORITHM", "HS256")
MAX_FAILED_ATTEMPTS = int(os.getenv("MAX_FAILED_ATTEMPTS", "5"))
LOCKOUT_MINUTES = int(os.getenv("LOCKOUT_MINUTES", "15"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    def __init__(self, repo: AuthRepository):
        self.repo = repo

    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    def _create_token(self, user_id: int, token_type: str, ttl: timedelta) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user_id),
            "token_type": token_type,
            "iat": now,
            "exp": now + ttl,
        }
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    def create_access_token(self, user_id: int) -> str:
        return self._create_token(user_id, "access", timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))

    def create_refresh_token(self, user_id: int) -> str:
        return self._create_token(user_id, "refresh", timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))

    def create_token_pair(self, user_id: int) -> dict:
        return {
            "access_token": self.create_access_token(user_id),
            "refresh_token": self.create_refresh_token(user_id),
            "token_type": "bearer",
        }

    def _is_blacklisted(self, jti: str, user_id: int) -> bool:
        return self.repo.db.query(TokenBlacklist).filter(TokenBlacklist.jti == jti, TokenBlacklist.user_id == user_id).first() is not None

    def blacklist_token(self, token: str, user_id: int) -> None:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        jti = payload.get("jti") or payload.get("sub")
        expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        self.repo.db.add(TokenBlacklist(jti=str(jti), user_id=user_id, expires_at=expires_at))
        self.repo.db.commit()

    def check_brute_force(self, username: str) -> None:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=LOCKOUT_MINUTES)
        recent_attempts = (
            self.repo.db.query(LoginAttempt)
            .filter(LoginAttempt.username == username, LoginAttempt.created_at >= cutoff)
            .order_by(LoginAttempt.created_at.desc())
            .all()
        )
        failed = sum(1 for attempt in recent_attempts if not attempt.success)
        if failed >= MAX_FAILED_ATTEMPTS:
            raise HTTPException(status_code=429, detail="Too many failed login attempts. Try again later.")

    def record_login_attempt(self, username: str, success: bool) -> None:
        self.repo.db.add(LoginAttempt(username=username, success=success))
        self.repo.db.commit()

    def require_mfa(self, user: Registration) -> bool:
        return False

    def authenticate(self, username: str, password: str) -> Optional[Registration]:
        self.check_brute_force(username)
        user = self.repo.get_by_email(username) or self.repo.get_by_username(username)
        if not user:
            self.record_login_attempt(username, False)
            return None
        if not self.verify_password(password, user.pass_hash):
            self.record_login_attempt(username, False)
            return None
        if not user.is_active:
            self.record_login_attempt(username, False)
            return None
        self.record_login_attempt(username, True)
        return user

    def register_new_user(self, data: UserRegisterInput) -> Registration:
        normalized_email = (str(data.email) or "").strip().lower()
        if self.repo.get_by_email(normalized_email):
            raise HTTPException(status_code=400, detail="Email already registered")

        raw_username = (data.username or str(data.email).split("@", 1)[0]).strip()
        normalized_username = raw_username.lower()
        if self.repo.get_by_username(normalized_username):
            raise HTTPException(status_code=400, detail="Username already registered")

        last_user = self.repo.db.query(Registration.user_id).order_by(Registration.user_id.desc()).first()
        last_user_id = None
        if last_user:
            raw_last_user_id = last_user[0]
            if raw_last_user_id is not None:
                last_user_id = int(raw_last_user_id)
        next_user_id = (last_user_id + 1) if last_user_id is not None else 1

        hashed = self.hash_password(data.password)
        new_user = Registration(
            user_id=next_user_id,
            first_name=(data.first_name or "User").strip(),
            last_name=(data.last_name or "").strip(),
            username=normalized_username,
            email=normalized_email,
            pass_hash=hashed,
            preferred_language="en",
            country="US",
        )
        return self.repo.create_user(new_user)