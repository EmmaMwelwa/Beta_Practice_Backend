from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from vuka.database import Base
from vuka.models.userprogress import UserProgress
from vuka.models.verifiedassessment import VerifiedAssessment


class Registration(Base):
    __tablename__ = "registration"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False, index=True)
    email = Column(String(100), nullable=False, index=True)

    user_progress = relationship(
        "UserProgress",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    verified_assessment = relationship(
        "VerifiedAssessment",
        back_populates="user",
        cascade="all, delete-orphan",
    )



