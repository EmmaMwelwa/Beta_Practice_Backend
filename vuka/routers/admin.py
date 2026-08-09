import os

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from vuka.database import get_db
from vuka.schemas.registration import (
    RegistrationResponse,
    RegistrationUpdate,
)
from vuka.services.auth import AuthService
from vuka.services import registration as registration_service
from vuka.dependency import get_current_user

ADMIN_BOOTSTRAP_KEY = os.getenv("ADMIN_BOOTSTRAP_KEY")

router = APIRouter(
    tags=["Admin"],
)

class BootstrapAdminRequest(BaseModel):
    user_id: int
    bootstrap_key: str

def require_admin(current_user=Depends(get_current_user)):
    if current_user.user_type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admins only"
        )
    return current_user


@router.post("/bootstrap", response_model=RegistrationResponse)
def bootstrap_admin(
    payload: BootstrapAdminRequest,
    db: Session = Depends(get_db),
):

    if not ADMIN_BOOTSTRAP_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ADMIN_BOOTSTRAP_KEY is not configured on the server",
        )
    if payload.bootstrap_key != ADMIN_BOOTSTRAP_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid bootstrap key",
        )

    user = registration_service.update_registration(
        db,
        payload.user_id,
        RegistrationUpdate(user_type="admin"),
    )
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("/users", response_model=list[RegistrationResponse])
def get_users(
    db: Session = Depends(get_db),
    current_user=Depends(require_admin),
):
    return registration_service.get_registrations(db)


@router.get("/users/{user_id}", response_model=RegistrationResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin),
):
    return registration_service.get_registration(db, user_id)

@router.patch("/users/{user_id}", response_model=RegistrationResponse)
def update_user(
    user_id: int,
    registration: RegistrationUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin),
):
    return registration_service.update_registration(
        db,
        user_id,
        registration,
    )

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin),
):
    return registration_service.delete_registration(
        db,
        user_id,
    )