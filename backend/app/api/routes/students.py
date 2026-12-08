"""Protected student profile endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_student
from app.db.session import get_db
from app.models.student import Student
from app.schemas.student import StudentResponse
from app.services.streak_service import touch_student_streak

router = APIRouter(prefix="/students", tags=["Students"])


@router.get("/profile", response_model=StudentResponse)
def get_student_profile(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> StudentResponse:
    """Return the currently authenticated student's profile and refresh daily streak."""
    updated = touch_student_streak(db, current_student)
    return StudentResponse.model_validate(updated)
