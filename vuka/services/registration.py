from sqlalchemy.orm import Session

import vuka.repositories.registration as registration_repo
from vuka.schemas.registration import (
    RegistrationCreate,
    RegistrationUpdate,
)


def create_registration(db: Session, registration: RegistrationCreate):
    return registration_repo.create_registration(db, registration)


def get_registrations(db: Session):
    return registration_repo.get_registrations(db)


def get_registration(db: Session, user_id: int):
    return registration_repo.get_registration(db, user_id)


def update_registration(
    db: Session,
    user_id: int,
    registration: RegistrationUpdate,
):
    return registration_repo.update_registration(
        db,
        user_id,
        registration,
    )


def delete_registration(
    db: Session,
    user_id: int,
):
    return registration_repo.delete_registration(
        db,
        user_id,
    )