"""Authentication routes for student registration and JWT login."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.student import Student
from app.schemas.student import (
    StudentLoginRequest,
    StudentRegisterRequest,
    StudentResponse,
    TokenResponse,
)
from app.services.streak_service import touch_student_streak

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_student(
    payload: StudentRegisterRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Register a new student, hash their password, and issue a JWT token."""
    existing = (
        db.query(Student)
        .filter(
            or_(
                Student.email == payload.email,
                Student.usn == payload.usn,
            )
        )
        .first()
    )
    if existing is not None:
        conflict_field = "email" if existing.email == payload.email else "USN"
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A student with this {conflict_field} is already registered.",
        )

    student = Student(
        name=payload.name,
        email=payload.email,
        usn=payload.usn,
        roll_number=payload.roll_number,
        password_hash=hash_password(payload.password),
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    student = touch_student_streak(db, student)

    token = create_access_token(
        subject=student.id,
        extra_claims={"email": student.email, "usn": student.usn},
    )
    return TokenResponse(
        access_token=token,
        student=StudentResponse.model_validate(student),
    )


@router.post("/login", response_model=TokenResponse)
def login_student(
    payload: StudentLoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Authenticate an existing student by email and password."""
    student = db.query(Student).filter(Student.email == payload.email).first()
    if student is None or not verify_password(payload.password, student.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    student = touch_student_streak(db, student)

    token = create_access_token(
        subject=student.id,
        extra_claims={"email": student.email, "usn": student.usn},
    )
    return TokenResponse(
        access_token=token,
        student=StudentResponse.model_validate(student),
    )
