from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from vuka.models.registration import Registration


class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _normalize(value: str) -> str:
        return value.strip().lower()

    def get_by_id(self, user_id: int) -> Optional[Registration]:
        return self.db.get(Registration, user_id)

    def get_by_email(self, email: str) -> Optional[Registration]:
        normalized_email = self._normalize(email)
        return self.db.query(Registration).filter(func.lower(Registration.email) == normalized_email).first()

    def get_by_username(self, username: str) -> Optional[Registration]:
        normalized_username = self._normalize(username)
        return self.db.query(Registration).filter(func.lower(Registration.username) == normalized_username).first()

    def create_user(self, user_obj: Registration) -> Registration:
        self.db.add(user_obj)
        self.db.commit()
        self.db.refresh(user_obj)
        return user_obj