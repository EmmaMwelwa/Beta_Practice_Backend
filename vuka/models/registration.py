from sqlalchemy import Boolean, Integer
from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from vuka.database import Base

class Registration(Base):
    __tablename__ = "registrations"
    user_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True,
        nullable=False
    )

    first_name = Column(
            String,
            nullable=False
            )

    last_name = Column(
        String,
        nullable=False
        )


    username = Column(
       String,
       unique=True,
       nullable=False
   )


    email = Column(
       String,
       unique=True,
       nullable=False
   )


    pass_hash = Column(
       String,
       nullable=False
   )


    preferred_language = Column(
       String,
       nullable=True
   )


    country = Column(
       String,
       nullable=True
   )


    is_verified = Column(
       Boolean,
       default=False
   )
    is_active = Column(
    Boolean,
     nullable=False, server_default="true"
     )

    user_type = Column(
       String,
       nullable=False,
       server_default="user",
   )


    created_at = Column(
       DateTime(timezone=True),
       server_default=func.now()
   )


    onboarding = relationship(
       "Onboarding",
       back_populates="registration",
       cascade="all, delete-orphan",
       uselist=False,
   )