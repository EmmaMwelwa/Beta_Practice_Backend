from datetime import datetime, timedelta, timezone
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from vuka.models.userprogress import UserProgress
from vuka.repositories.userprogress import UserProgressRepository
from vuka.repositories.verifiedassessment import VerifiedAssessmentRepository
from vuka.repositories.registration import RegistrationRepository  # FIX: was missing entirely
from vuka.schemas.userprogress import (
    UserProgressCreate, UserProgressUpdate, ProgressSummary,
    CategoryScore, CompletedAssessment, WeeklyActivityDay,
)

WEEKDAY_LABELS = ["M", "T", "W", "T", "F", "S", "S"]


class UserProgressService:
    def __init__(self, db: Session):
        self.repo = UserProgressRepository(db)
        #self.registration_repo = RegistrationRepository(db)
        self.assessment_repo = VerifiedAssessmentRepository(db)

    def _build_performance_payload(self, score: int) -> dict:
        if 75 <= score <= 100:
            return {"performance_tier": "High", "description": "Exceptional mastery of skills learnt.",
                    "what_happens_next": "Unlocks unlimited opportunities", "can_retake": False}
        if 50 <= score <= 74:
            return {"performance_tier": "Average", "description": "Satisfactory, grasps the core concepts.",
                    "what_happens_next": "Unlocks limited opportunities", "can_retake": False}
        return {"performance_tier": "Low", "description": "Unsatisfactory, missed core concepts.",
                "what_happens_next": "Does not unlock opportunities. Given chances to retake assessments.",
                "can_retake": True}

    def _compute_streak(self, user_id: int, activity_date) -> int:
        last_record = self.repo.get_most_recent(user_id)
        if not last_record:
            return 1
        gap_days = (activity_date - last_record.assessment.assessment_date.date()).days
        if gap_days <= 0:
            return last_record.streak_count
        if gap_days == 1:
            return last_record.streak_count + 1
        return 1

    def create(self, payload: UserProgressCreate) -> UserProgress:
        if not self.registration_repo.get(payload.user_id):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
        assessment = self.assessment_repo.get(payload.assessment_id)
        if not assessment:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Verified assessment not found")
        if assessment.user_id != payload.user_id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Assessment does not belong to this user")

        streak_count = self._compute_streak(payload.user_id, assessment.assessment_date.date())
        data = {
            "user_id": payload.user_id,
            "assessment_id": payload.assessment_id,
            "score": assessment.score,
            "streak_count": streak_count,
        }
        return self.repo.create(data)

    def get(self, progress_id: int) -> UserProgress:
        db_obj = self.repo.get(progress_id)
        if not db_obj:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Progress record not found")
        return db_obj

    def get_all(self) -> List[UserProgress]:
        return self.repo.list()

    def list_by_user(self, user_id: int) -> List[UserProgress]:
        return self.repo.list_by_user(user_id)

    def update(self, progress_id: int, payload: UserProgressUpdate) -> UserProgress:
        db_obj = self.get(progress_id)
        return self.repo.update(db_obj, payload.model_dump(exclude_unset=True))

    def delete(self, progress_id: int) -> None:
        self.repo.delete(self.get(progress_id))

    def get_summary(self, user_id: int) -> ProgressSummary:
        if not self.registration_repo.get(user_id):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
        today = datetime.now(timezone.utc).date()
        week_start = today - timedelta(days=today.weekday())
        active_dates = self.repo.get_active_dates_in_range(user_id, week_start, week_start + timedelta(days=6))
        weekly_activity = [
            WeeklyActivityDay(weekday=WEEKDAY_LABELS[i], date=week_start + timedelta(days=i),
                               completed=(week_start + timedelta(days=i)) in active_dates)
            for i in range(7)
        ]
        most_recent = self.repo.get_most_recent(user_id)
        return ProgressSummary(
            overall_progress=self.repo.get_average_score(user_id),
            category_breakdown=[CategoryScore(category=c, average_score=a) for c, a in self.repo.get_average_score_by_category(user_id)],
            current_streak=most_recent.streak_count if most_recent else 0,
            weekly_activity=weekly_activity,
            completed_assessments=[CompletedAssessment(category=c, assessment_date=d, score=s) for c, d, s in self.repo.get_recent_completed(user_id, limit=5)],
        )