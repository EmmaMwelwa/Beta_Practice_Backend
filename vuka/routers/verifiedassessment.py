from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from vuka.services.verifiedassessment import VerifiedAssessmentService
from vuka.schemas.verifiedassessment import (
    VerifiedAssessmentCreate, VerifiedAssessmentUpdate, VerifiedAssessmentResponse, AssessmentSubmission,
)

router = APIRouter(prefix="/verified-assessment", tags=["Verified Assessment"])


def get_verified_assessment_service(db: Session = Depends(get_db)):  # FIX: Depends() added
    return VerifiedAssessmentService(db)


@router.post("/", response_model=VerifiedAssessmentResponse, status_code=201)
def create_assessment(assessment: VerifiedAssessmentCreate, service: VerifiedAssessmentService = Depends(get_verified_assessment_service)):
    return service.create(assessment)


@router.patch("/{assessment_id}/submit", response_model=VerifiedAssessmentResponse)
def submit_assessment(assessment_id: int, submission: AssessmentSubmission, service: VerifiedAssessmentService = Depends(get_verified_assessment_service)):
    return service.submit(assessment_id, submission)


@router.get("/{assessment_id}", response_model=VerifiedAssessmentResponse)
def get_one(assessment_id: int, service: VerifiedAssessmentService = Depends(get_verified_assessment_service)):
    return service.get_by_id(assessment_id)


@router.patch("/{assessment_id}", response_model=VerifiedAssessmentResponse)
def update_assessment(assessment_id: int, assessment_update: VerifiedAssessmentUpdate, service: VerifiedAssessmentService = Depends(get_verified_assessment_service)):
    return service.update(assessment_id, assessment_update)


@router.delete("/{assessment_id}")
def delete(assessment_id: int, service: VerifiedAssessmentService = Depends(get_verified_assessment_service)):
    service.delete(assessment_id)
    return {"message": "Assessment deleted successfully"}