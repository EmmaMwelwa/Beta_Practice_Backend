from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from vuka.database import Base


class VerifiedAssessment(Base):
    __tablename__ = "verified_assessments"

    assessment_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("registration.user_id"), nullable=False)
    category = Column(String(50), nullable=False)
    score = Column(Integer, nullable=False, default=0)
    assessment_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    assessment = relationship("UserProgress", back_populates="assessment")
    user = relationship("Registration", back_populates="verified_assessment")