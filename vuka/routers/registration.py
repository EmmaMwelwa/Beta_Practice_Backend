from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from vuka.database import get_db
from vuka.schemas.registration import RegistrationCreate, RegistrationResponse, RegistrationUpdate
from vuka.services import registration as registration_service

router = APIRouter(tags=["Registration"])


@router.post("/", response_model=RegistrationResponse, status_code=status.HTTP_201_CREATED)
def create_registration(payload: RegistrationCreate, db: Session = Depends(get_db)):
    return registration_service.create_registration(db, payload)


@router.get("/", response_model=list[RegistrationResponse])
def get_registrations(db: Session = Depends(get_db)):
    return registration_service.get_registrations(db)


@router.get("/{user_id}", response_model=RegistrationResponse)
def get_registration(user_id: int, db: Session = Depends(get_db)):
    user = registration_service.get_registration(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.patch("/{user_id}", response_model=RegistrationResponse)
def update_registration(user_id: int, payload: RegistrationUpdate, db: Session = Depends(get_db)):
    user = registration_service.update_registration(db, user_id, payload)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_registration(user_id: int, db: Session = Depends(get_db)):
    user = registration_service.delete_registration(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return None
