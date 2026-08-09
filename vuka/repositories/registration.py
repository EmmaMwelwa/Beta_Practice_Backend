from sqlalchemy.orm import Session
from vuka.models.registration import Registration


class RegistrationRepository:
    def __init__(self, db: Session):
        self.db = db
        self.model = Registration

    def get(self, user_id: int) -> Registration | None:
        return self.db.get(self.model, user_id)
