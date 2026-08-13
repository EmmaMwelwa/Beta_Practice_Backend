from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from vuka.repositories.verifiedassessment import VerifiedAssessmentRepository
from vuka.schemas.verifiedassessment import (
    VerifiedAssessmentCreate,
    VerifiedAssessmentUpdate,
    AssessmentSubmission,
)


class VerifiedAssessmentService:
    def __init__(self, db: Session):
        self.repository = VerifiedAssessmentRepository(db)

    def create(self, data: VerifiedAssessmentCreate):
        return self.repository.create(user_id=data.user_id, category=data.category, score=0)

    def get_all(self):
        return self.repository.get_all()

    def get_by_id(self, assessment_id: int):
        assessment = self.repository.get_by_id(assessment_id)
        if not assessment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")
        return assessment

    def submit(self, assessment_id: int, submission: AssessmentSubmission):
        assessment = self.get_by_id(assessment_id)
        if assessment.user_id != submission.user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Assessment does not belong to the user.")

        total = len(submission.answers) or 1
        correct = sum(1 for a in submission.answers if a.is_correct)
        computed_score = round((correct / total) * 100)

        return self.repository.update(assessment_id, VerifiedAssessmentUpdate(score=computed_score))

    def update(self, assessment_id: int, assessment_update: VerifiedAssessmentUpdate):
        assessment = self.repository.update(assessment_id, assessment_update)
        if not assessment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found.")
        return assessment 

    def delete(self, assessment_id: int):
        return self.repository.delete(assessment_id)