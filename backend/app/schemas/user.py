import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

from app.models.user import UserRole


class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
PublicRole = Literal[UserRole.CANDIDATE, UserRole.EMPLOYER]


class UserCreate(UserBase):
    first_name: Name
    last_name: Name
    password: str = Field(min_length=8)
    role: PublicRole = UserRole.CANDIDATE

    @field_validator("password")
    @classmethod
    def validate_password_size(cls, password: str) -> str:
        if len(password.encode()) > 72:
            raise ValueError("Password must fit within 72 UTF-8 bytes")
        return password


class UserUpdate(BaseModel):
    first_name: Name | None = None
    last_name: Name | None = None

    @field_validator("first_name", "last_name")
    @classmethod
    def reject_null_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Names cannot be cleared")
        return value


class UserRead(UserBase):
    id: uuid.UUID
    role: UserRole
    is_active: bool
    created_at: datetime
    
    # Allows Pydantic to read data from SQLAlchemy model objects
    model_config = ConfigDict(from_attributes=True)

class CandidateProfileBase(BaseModel):
    bio: str | None = None
    education: str | None = None
    skills: str | None = None
    default_resume_url: str | None = None


class CandidateProfileCreate(CandidateProfileBase):
    pass


class CandidateProfileUpdate(CandidateProfileBase):
    pass


class CandidateProfileRead(CandidateProfileBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserReadWithProfile(UserRead):
    profile: CandidateProfileRead | None = None
