from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from vuka.services.userprogress import UserProgressService
from vuka.schemas.userprogress import UserProgressCreate, UserProgressResponse, ProgressSummary

router = APIRouter(prefix="/user-progress", tags=["User Progress"])


def get_user_progress_service(db: Session = Depends(get_db)): 
    return UserProgressService(db)


@router.post("/", response_model=UserProgressResponse, status_code=201)
def create_progress(progress: UserProgressCreate, service: UserProgressService = Depends(get_user_progress_service)):
    
    return service.create(progress)


@router.get("/summary/{user_id}", response_model=ProgressSummary)
def get_user_dashboard_summary(user_id: int, service: UserProgressService = Depends(get_user_progress_service)):
    return service.get_summary(user_id)


@router.get("/{progress_id}", response_model=UserProgressResponse)
def get_one_progress_record(progress_id: int, service: UserProgressService = Depends(get_user_progress_service)):
    return service.get(progress_id)


@router.delete("/{progress_id}")
def delete(progress_id: int, service: UserProgressService = Depends(get_user_progress_service)):
    service.delete(progress_id)
    return {"message": "Progress deleted successfully"}