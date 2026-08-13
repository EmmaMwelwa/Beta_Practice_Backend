from datetime import datetime
from pydantic import BaseModel
from typing import Any


class VerifiedAssessmentCreate(BaseModel):
    user_id: int
    category: str


class VerifiedAssessmentResponse(BaseModel):
    assessment_id: int
    user_id: int
    category: str
    score: int
    assessment_date: datetime
    model_config = {"from_attributes": True}


class AnswerItem(BaseModel):
    question_id: str
    is_correct: bool


class AssessmentSubmission(BaseModel):
    user_id: int
    assessment_id: int
    answers: list[AnswerItem]


class VerifiedAssessmentUpdate(BaseModel):
    category: str | None = None
    score: int | None = None