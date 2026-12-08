"""Phase 4 and 5 tests for domains, dashboard aggregation, and interview configuration."""

from datetime import datetime, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.routes.domains import list_domains, list_questions
from app.api.routes.interviews import (
    get_interview_history,
    get_interview_session,
    start_interview,
)
from app.api.routes.performance import get_student_dashboard
from app.core.security import hash_password
from app.db.base import Base
from app.main import app
from app.models.analytics import LearningRecommendation
from app.models.interview import InterviewSession, StudentAnswer
from app.models.student import Student
from app.schemas.interview import InterviewStartRequest
from app.seed.question_bank import seed_domains_and_questions


@pytest.fixture()
def db_session() -> Session:
    """Provide an isolated in-memory SQLAlchemy session for Phase 4-5 tests."""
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


def _create_student(db: Session, email: str, usn: str) -> Student:
    student = Student(
        name="Preethi U D",
        email=email,
        usn=usn,
        roll_number="28",
        password_hash=hash_password("Password123"),
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


def test_phase4_5_routes_registered_in_openapi() -> None:
    paths = set(app.openapi()["paths"].keys())
    assert "/api/domains" in paths
    assert "/api/questions" in paths
    assert "/api/interviews/start" in paths
    assert "/api/interviews/history" in paths
    assert "/api/interviews/{session_id}" in paths
    assert "/api/performance/dashboard" in paths


def test_seed_is_idempotent_and_domains_list(db_session: Session) -> None:
    first = seed_domains_and_questions(db_session)
    assert first["domains_created"] == 6
    assert first["questions_created"] >= 18

    second = seed_domains_and_questions(db_session)
    assert second["domains_created"] == 0
    assert second["questions_created"] == 0

    domains = list_domains(db=db_session)
    assert len(domains) == 6
    assert all(d.question_count > 0 for d in domains)


def test_start_interview_and_dashboard_aggregation(db_session: Session) -> None:
    student = _create_student(db_session, "preethi@example.com", "1TE25CS209")
    other_student = _create_student(db_session, "other@example.com", "1TE25CS210")

    domains = list_domains(db=db_session)
    dsa_domain = next(d for d in domains if d.slug == "dsa")

    questions = list_questions(
        domain_id=dsa_domain.id,
        topic=None,
        difficulty="Beginner",
        db=db_session,
        _=student,
    )
    assert len(questions) >= 1

    # Fresh dashboard starts empty
    empty_dash = get_student_dashboard(db=db_session, current_student=student)
    assert empty_dash.total_interviews_completed == 0
    assert empty_dash.average_score == 0.0
    assert empty_dash.recent_attempts == []

    # Invalid domain raises 404
    with pytest.raises(HTTPException) as bad_domain:
        start_interview(
            InterviewStartRequest(domain_id=9999),
            db=db_session,
            current_student=student,
        )
    assert bad_domain.value.status_code == 404

    # Start a configured interview
    started = start_interview(
        InterviewStartRequest(
            domain_id=dsa_domain.id,
            topic="Arrays & Hashing",
            difficulty="Beginner",
            total_questions=5,
            duration_minutes=15,
            mode="Adaptive",
        ),
        db=db_session,
        current_student=student,
    )
    assert started.question_number == 1
    assert started.session.domain_name == dsa_domain.name
    assert started.session.mode == "Adaptive"
    assert started.current_question.domain_id == dsa_domain.id

    # Owner can restore session; another student gets 404
    restored = get_interview_session(
        session_id=started.session.id, db=db_session, current_student=student
    )
    assert restored.current_question.id == started.current_question.id

    with pytest.raises(HTTPException) as forbidden_restore:
        get_interview_session(
            session_id=started.session.id,
            db=db_session,
            current_student=other_student,
        )
    assert forbidden_restore.value.status_code == 404

    # Simulate completion & recommendation to verify dashboard aggregation
    session_row = (
        db_session.query(InterviewSession)
        .filter(InterviewSession.id == started.session.id)
        .first()
    )
    session_row.status = "completed"
    session_row.overall_score = 8.4
    session_row.ended_at = datetime.now(timezone.utc)

    db_session.add(
        StudentAnswer(
            session_id=session_row.id,
            question_id=started.current_question.id,
            question_order=1,
            answer_text="Contiguous capacity doubles on resize for amortized O(1).",
            score=8.4,
            correctness=8.5,
            completeness=8.3,
        )
    )
    db_session.add(
        LearningRecommendation(
            student_id=student.id,
            domain_id=dsa_domain.id,
            weak_topic="Dynamic Programming",
            recommended_topics=["Arrays & Hashing", "Searching & Sorting"],
            recommended_difficulty="Beginner",
            action_plan="Reinforce recursion memoization patterns.",
        )
    )
    db_session.commit()

    dash = get_student_dashboard(db=db_session, current_student=student)
    assert dash.total_interviews_completed == 1
    assert dash.total_questions_answered == 1
    assert dash.average_score == 8.4
    assert dash.strongest_domain == dsa_domain.name
    assert len(dash.recent_attempts) == 1
    assert len(dash.domain_performance) == 1
    assert len(dash.recommended_topics) == 1

    history = get_interview_history(db=db_session, current_student=student)
    assert len(history) == 1
    assert history[0].answered_count == 1
