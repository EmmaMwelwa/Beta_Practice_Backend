import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from vuka.database import get_db
from vuka.dependency import get_current_user
from vuka.models.registration import Registration
from vuka.schemas.auth import UserRegisterInput, UserResponse, TokenResponse
from vuka.schemas.authextended import MFAChallengeResponse, LogoutRequest, RefreshTokenRequest, TokenPair
from vuka.schemas.registration import RegistrationSelfUpdate, RegistrationResponse
from vuka.repositories.auth import AuthRepository
from vuka.services.auth import AuthService, SECRET_KEY, ALGORITHM
from vuka.services import registration as registration_service

router = APIRouter(tags=["Authentication"])


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    repo = AuthRepository(db)
    return AuthService(repo)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: UserRegisterInput, auth_service: AuthService = Depends(get_auth_service)):
    return auth_service.register_new_user(data)


@router.post("/login", response_model=TokenPair)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthService = Depends(get_auth_service),
):
    user = auth_service.authenticate(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    if auth_service.require_mfa(user):
        return {"access_token": "", "refresh_token": "", "token_type": "bearer"}

    return auth_service.create_token_pair(user.user_id)


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshTokenRequest, auth_service: AuthService = Depends(get_auth_service)):
    try:
        decoded = jwt.decode(payload.refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid refresh token") from exc

    if decoded.get("token_type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user_id = int(decoded["sub"])
    return {"access_token": auth_service.create_access_token(user_id), "token_type": "bearer"}


@router.post("/logout", response_model=dict)
def logout(payload: LogoutRequest, auth_service: AuthService = Depends(get_auth_service)):
    if payload.refresh_token:
        try:
            decoded = jwt.decode(payload.refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        except jwt.PyJWTError as exc:
            raise HTTPException(status_code=401, detail="Invalid refresh token") from exc
        auth_service.blacklist_token(payload.refresh_token, int(decoded["sub"]))
    return {"message": "Logged out"}


@router.post("/mfa/setup", response_model=MFAChallengeResponse)
def setup_mfa(current_user: Registration = Depends(get_current_user)):
    return {"message": f"MFA setup requested for {current_user.email}", "requires_mfa": True}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: Registration = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=RegistrationResponse)
def update_me(
    payload: RegistrationSelfUpdate,
    current_user: Registration = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return registration_service.update_registration(db, current_user.user_id, payload)


@router.delete("/me", response_model=dict)
def delete_me(
    current_user: Registration = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    registration_service.delete_registration(db, current_user.user_id)
    return {"detail": "Account deactivated"}