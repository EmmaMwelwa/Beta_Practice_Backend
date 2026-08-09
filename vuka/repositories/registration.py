from sqlalchemy.orm import Session

from vuka.models.registration import Registration
from vuka.schemas.registration import (
    RegistrationCreate,
    RegistrationUpdate,
)


def create_registration(
    db: Session,
    registration: RegistrationCreate,
):
    registration_data = registration.model_dump()

    db_registration = Registration(**registration_data)

    db.add(db_registration)
    db.commit()
    db.refresh(db_registration)

    return db_registration


def get_registrations(db: Session):
    return (
        db.query(Registration)
        .filter(Registration.is_active == True)
        .all()
    )


def get_registration(
    db: Session,
    user_id: int,
):
    return (
        db.query(Registration)
        .filter(
            Registration.user_id == user_id,
            Registration.is_active == True,
        )
        .first()
    )


def update_registration(
    db: Session,
    user_id: int,
    registration: RegistrationUpdate,
):
    user = get_registration(db, user_id)

    if not user:
        return None

    updates = registration.model_dump(exclude_unset=True)

    for key, value in updates.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    return user


def delete_registration(
    db: Session,
    user_id: int,
):
    user = (
        db.query(Registration)
        .filter(Registration.user_id == user_id)
        .first()
    )

    if user is None:
        return None

    user.is_active = False

    db.commit()
    db.refresh(user)

    return user