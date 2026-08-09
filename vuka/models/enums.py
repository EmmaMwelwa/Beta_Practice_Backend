from enum import Enum


class GenderEnum(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class UserTypeEnum(str, Enum):
    STUDENT = "student"
    ADMIN = "admin"
