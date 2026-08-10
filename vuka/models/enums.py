import enum


class CategoryEnum(str, enum.Enum):
    TECHNICAL_SKILLS = "technical_skills"
    SOFT_SKILLS = "soft_skills"
    CAREER_READINESS = "career_readiness"
    DIGITAL_LITERACY = "digital_literacy"

    
class UserTypeEnum(str, enum.Enum):
    STUDENT = "student"
    GRADUATE = "highschool_graduate"


class SubjectFieldEnum(str, enum.Enum):
    TECH = "tech"
    FINTECH = "fintech"
    ENGINEERING = "engineering"
    BUSINESS = "business"
    HEALTHCARE = "healthcare"
    CREATIVE_ARTS = "creative_arts"
    OTHER = "other"


class GenderEnum(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class UserTypeEnum(str, Enum):
    STUDENT = "student"
    ADMIN = "admin"
