from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from vuka.database import get_db
from vuka.services.userprogress import UserProgressService
from vuka.schemas.verifiedassessment import AssessmentSubmission
from vuka.schemas.userprogress import (
    UserProgressCreate, 
    UserProgressResponse, 
    ProgressSummary
)

router = APIRouter(prefix="/user-progress", tags=["User Progress"])

def get_user_progress_service(db: Session) -> UserProgressService:
    return UserProgressService(db)

@router.post("/", response_model=UserProgressResponse, status_code=201)
def create_progress(progress: UserProgressCreate, db: Session = Depends(get_db)):
    service = get_user_progress_service(db)
    return service.create(progress)

@router.get("/", response_model=list[UserProgressResponse])
def get_all_progress_records(db: Session = Depends(get_db)):
    service = get_user_progress_service(db)
    return service.get_all()

@router.get("/summary/{user_id}", response_model=ProgressSummary)
def get_user_dashboard_summary(user_id: int, db: Session = Depends(get_db)):
    service = get_user_progress_service(db)
    return service.get_summary(user_id)

@router.get("/{progress_id}", response_model=UserProgressResponse)
def get_one_progress_record(progress_id: int, db: Session = Depends(get_db)):
    service = get_user_progress_service(db)
    return service.get(progress_id)

@router.patch("/{progress_id}/submit", response_model=UserProgressResponse)
def submit_assessment_for_evaluation(
    progress_id: int,
    submission: AssessmentSubmission,
    db: Session = Depends(get_db),
):
    service = get_user_progress_service(db)
    return service.evaluate_mock_and_process(progress_id, submission)

@router.delete("/{progress_id}")
def delete(progress_id: int, db: Session = Depends(get_db)):
    service = get_user_progress_service(db)
    service.delete(progress_id)
    return {"message": "Progress deleted successfully"}