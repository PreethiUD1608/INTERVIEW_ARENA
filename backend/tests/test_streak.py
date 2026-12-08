"""Tests for daily fire streak tracking and 7-day activity strip."""

from datetime import date, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.security import hash_password
from app.db.base import Base
from app.models.student import Student
from app.services.streak_service import (
    get_weekly_streak_activity,
    touch_student_streak,
)


@pytest.fixture()
def db_session() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_daily_streak_increment_same_day_and_reset(db_session: Session) -> None:
    student = Student(
        name="Preethi U D",
        email="preethi@bmsit.in",
        usn="1TE25CS209",
        roll_number="28",
        password_hash=hash_password("Password123"),
    )
    db_session.add(student)
    db_session.commit()
    db_session.refresh(student)

    day1 = date(2026, 11, 25)
    day2 = day1 + timedelta(days=1)
    day3 = day1 + timedelta(days=2)
    day5 = day1 + timedelta(days=4)

    touch_student_streak(db_session, student, active_date=day1)
    assert student.current_streak == 1
    assert student.longest_streak == 1

    # Same day activity should not double increment
    touch_student_streak(db_session, student, active_date=day1)
    assert student.current_streak == 1

    # Consecutive days
    touch_student_streak(db_session, student, active_date=day2)
    assert student.current_streak == 2
    assert student.longest_streak == 2

    touch_student_streak(db_session, student, active_date=day3)
    assert student.current_streak == 3
    assert student.longest_streak == 3

    weekly = get_weekly_streak_activity(db_session, student, reference_date=day3)
    assert len(weekly) == 7
    assert sum(1 for item in weekly if item["active"]) == 3

    # Missed day4 -> resets current streak to 1 while preserving longest_streak
    touch_student_streak(db_session, student, active_date=day5)
    assert student.current_streak == 1
    assert student.longest_streak == 3
