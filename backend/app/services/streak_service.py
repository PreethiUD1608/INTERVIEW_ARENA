"""Daily practice streak calculation and 7-day activity helpers."""

from datetime import date, datetime, timedelta
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.interview import InterviewSession
from app.models.student import Student


def _today_local() -> date:
    return datetime.now().astimezone().date()


def touch_student_streak(
    db: Session,
    student: Student,
    active_date: Optional[date] = None,
) -> Student:
    """Update student's daily usage streak for the given calendar day."""
    today = active_date or _today_local()
    last_date = student.last_active_date

    if last_date is None:
        student.current_streak = 1
        student.longest_streak = max(student.longest_streak or 0, 1)
        student.last_active_date = today
        db.commit()
        db.refresh(student)
        return student

    if last_date == today:
        if (student.current_streak or 0) < 1:
            student.current_streak = 1
            student.longest_streak = max(student.longest_streak or 0, 1)
            db.commit()
            db.refresh(student)
        return student

    if last_date == today - timedelta(days=1):
        student.current_streak = (student.current_streak or 0) + 1
    else:
        # Missed at least one day (or historical backdated test) -> restart at 1
        student.current_streak = 1

    student.longest_streak = max(
        student.longest_streak or 0, student.current_streak
    )
    student.last_active_date = today
    db.commit()
    db.refresh(student)
    return student


def get_weekly_streak_activity(
    db: Session,
    student: Student,
    reference_date: Optional[date] = None,
) -> List[Dict[str, object]]:
    """Build a 7-day activity strip highlighting consecutive streak days & sessions."""
    today = reference_date or _today_local()
    start_day = today - timedelta(days=6)

    session_dates = {
        s.started_at.astimezone().date()
        for s in db.query(InterviewSession)
        .filter(InterviewSession.student_id == student.id)
        .all()
        if s.started_at is not None
    }

    # Include continuous streak days ending on last_active_date
    streak_dates = set()
    if student.last_active_date and (student.current_streak or 0) > 0:
        for offset in range(min(student.current_streak, 7)):
            streak_dates.add(student.last_active_date - timedelta(days=offset))

    active_dates = session_dates | streak_dates
    days: List[Dict[str, object]] = []
    for i in range(7):
        day = start_day + timedelta(days=i)
        days.append(
            {
                "date": day.isoformat(),
                "label": day.strftime("%a"),
                "active": day in active_dates,
                "is_today": day == today,
            }
        )
    return days
