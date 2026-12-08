"""Pydantic schemas for student registration, login, and profile responses."""

import re
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
USN_PATTERN = re.compile(r"^[A-Za-z0-9]{5,30}$")


class StudentRegisterRequest(BaseModel):
    """Validated payload for registering a new student account."""

    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., max_length=255)
    usn: str = Field(..., min_length=5, max_length=30)
    roll_number: str = Field(..., min_length=1, max_length=20)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        cleaned = " ".join(value.strip().split())
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least 2 characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_PATTERN.match(cleaned):
            raise ValueError("Please provide a valid email address.")
        return cleaned

    @field_validator("usn")
    @classmethod
    def validate_usn(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if not USN_PATTERN.match(cleaned):
            raise ValueError(
                "USN must be 5 to 30 alphanumeric characters without spaces."
            )
        return cleaned

    @field_validator("roll_number")
    @classmethod
    def validate_roll_number(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Roll number is required.")
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, value: str) -> str:
        if not any(ch.isalpha() for ch in value) or not any(
            ch.isdigit() for ch in value
        ):
            raise ValueError(
                "Password must include at least one letter and one number."
            )
        return value


class StudentLoginRequest(BaseModel):
    """Payload for student email/password authentication."""

    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_PATTERN.match(cleaned):
            raise ValueError("Please provide a valid email address.")
        return cleaned


class StudentResponse(BaseModel):
    """Public student profile representation (excludes password hash)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    usn: str
    roll_number: str
    current_streak: int = 0
    longest_streak: int = 0
    last_active_date: Optional[date] = None
    created_at: datetime


class TokenResponse(BaseModel):
    """JWT access token paired with authenticated student profile."""

    access_token: str
    token_type: str = "bearer"
    student: StudentResponse
