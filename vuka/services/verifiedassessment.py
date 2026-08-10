from sqlalchemy.orm import Session
from vuka.repositories.verifiedassessment import VerifiedAssessmentRepository

class VerifiedAssessmentService:
    def __init__(self, db: Session):
        self.repository = VerifiedAssessmentRepository(db)

    def create(self, data):
        return self.repository.create(user_id=data.user_id, category=data.category, score=data.score)

    def get_all(self):
        return self.repository.get_all()

    def get_by_id(self, assessment_id: int):
        return self.repository.get_by_id(assessment_id)

    def update(self, assessment_id: int, assessment_update):
        return self.repository.update(assessment_id, assessment_update)

    def delete(self, assessment_id):
        return self.repository.delete(assessment_id)
