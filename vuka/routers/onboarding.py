from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from vuka.database import get_db
from vuka.schemas.onboarding import OnboardingCreate, OnboardingUpdate
from vuka.services import onboarding as onboarding_service


router = APIRouter(tags=["Onboarding"])


@router.post("/")
def create_onboarding(payload: OnboardingCreate, db: Session = Depends(get_db)):
   return onboarding_service.create_onboarding(db, payload)


@router.get("/")
def get_onboardings(db: Session = Depends(get_db)):
   return onboarding_service.get_onboardings(db)


@router.get("/{onboarding_id}")
def get_onboarding(onboarding_id: int, db: Session = Depends(get_db)):
   return onboarding_service.get_onboarding(db, onboarding_id)


@router.patch("/{onboarding_id}")
def update_onboarding(onboarding_id: int, payload: OnboardingUpdate, db: Session = Depends(get_db)):
   return onboarding_service.update_onboarding(db, onboarding_id, payload)


@router.delete("/{onboarding_id}")
def delete_onboarding(onboarding_id: int, db: Session = Depends(get_db)):
   return onboarding_service.delete_onboarding(db, onboarding_id)