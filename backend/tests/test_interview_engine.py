"""Phases 6-12 tests for evaluation, adaptive engine, end-to-end interview, and reports."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.routes.domains import list_domains
from app.api.routes.interviews import (
    end_interview_session,
    get_next_interview_question,
    start_interview,
    submit_interview_answer,
)
from app.api.routes.performance import get_performance_report, get_student_dashboard
from app.core.security import hash_password
from app.db.base import Base
from app.main import app
from app.models.question import Question
from app.models.student import Student
from app.schemas.interview import InterviewStartRequest, SubmitAnswerRequest
from app.services.adaptive_engine import compute_next_difficulty
from app.services.ai_evaluator import evaluate_answer
from app.services.rule_evaluator import evaluate_answer_rule_based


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


def _create_student(db: Session) -> Student:
    student = Student(
        name="Preethi U D",
        email="preethi@bmsit.in",
        usn="1TE25CS209",
        roll_number="28",
        password_hash=hash_password("Password123"),
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


def test_phases_6_to_12_routes_registered() -> None:
    paths = set(app.openapi()["paths"].keys())
    assert "/api/interviews/{session_id}/submit-answer" in paths
    assert "/api/interviews/{session_id}/next-question" in paths
    assert "/api/interviews/{session_id}/end" in paths
    assert "/api/performance/report/{session_id}" in paths


def test_rule_based_evaluator_scoring_and_hints() -> None:
    q = Question(
        id=1,
        domain_id=1,
        topic="Arrays & Hashing",
        difficulty="Beginner",
        question_text="Explain dynamic array append complexity.",
        expected_keywords=["capacity", "resize", "contiguous", "amortized", "O(1)"],
        expected_components=[
            "Contiguous memory with spare capacity",
            "Reallocation and copying when full",
            "Amortized O(1) append cost",
        ],
        hints=["Consider contiguous memory.", "Think about doubling capacity."],
        sample_answer="Dynamic arrays use contiguous memory and double capacity on resize for amortized O(1) append.",
        source="bank",
    )

    empty_res = evaluate_answer_rule_based(q, "   ", hints_used=0)
    assert empty_res["score"] == 0.0
    assert empty_res["evaluation_method"] == "rule_based"

    strong_text = (
        "A dynamic array allocates contiguous memory with extra spare capacity. "
        "When capacity is full, it triggers a resize and reallocation copying elements into a larger array, "
        "which yields amortized O(1) append cost over multiple insertions."
    )
    strong_no_hint = evaluate_answer_rule_based(q, strong_text, hints_used=0)
    strong_with_hints = evaluate_answer_rule_based(q, strong_text, hints_used=2)

    assert strong_no_hint["score"] >= 7.5
    assert strong_with_hints["score"] < strong_no_hint["score"]


def test_adaptive_difficulty_transitions() -> None:
    assert compute_next_difficulty("Beginner", 8.5)[0] == "Intermediate"
    assert compute_next_difficulty("Intermediate", 9.0)[0] == "Advanced"
    assert compute_next_difficulty("Advanced", 9.5)[0] == "Advanced"
    assert compute_next_difficulty("Intermediate", 6.5)[0] == "Intermediate"
    assert compute_next_difficulty("Intermediate", 3.0)[0] == "Beginner"
    assert compute_next_difficulty("Beginner", 2.0)[0] == "Beginner"


def test_ai_evaluator_with_mock_and_fallback(monkeypatch) -> None:
    q = Question(
        id=2,
        domain_id=1,
        topic="Indexing",
        difficulty="Intermediate",
        question_text="How does a B-Tree index speed up queries?",
        expected_keywords=["B-Tree", "O(log n)", "sorted"],
        expected_components=["Balanced tree avoids sequential scan"],
        hints=["Think about tree depth."],
        sample_answer="A B-Tree maintains sorted keys in a balanced tree for O(log n) lookup.",
        source="bank",
    )

    monkeypatch.setattr("app.services.ai_evaluator.has_configured_ai_provider", lambda: True)
    monkeypatch.setattr(
        "app.services.ai_evaluator.generate_structured_json",
        lambda **kwargs: {
            "score": 8.8,
            "correctness": 9.0,
            "completeness": 8.5,
            "strengths": ["Clear explanation of B-Tree balance."],
            "weaknesses": ["Could mention write overhead."],
            "missing_concepts": ["Write amplification"],
            "suggested_improved_answer": "Mention B-Tree O(log n) lookups and index maintenance cost on writes.",
        },
    )
    ai_res = evaluate_answer(q, "B-Tree keeps sorted keys balanced for O(log n) reads.", prefer_ai=True)
    assert ai_res["evaluation_method"] == "ai"
    assert ai_res["score"] == 8.8

    # Fallback when AI returns None
    monkeypatch.setattr("app.services.ai_evaluator.generate_structured_json", lambda **kwargs: None)
    fallback_res = evaluate_answer(q, "B-Tree keeps sorted keys.", prefer_ai=True)
    assert fallback_res["evaluation_method"] == "rule_based"


def test_full_interview_lifecycle_and_roadmap(db_session: Session) -> None:
    student = _create_student(db_session)
    domains = list_domains(db=db_session)
    assert len(domains) == 6
    dsa = next(d for d in domains if d.slug == "dsa")
    assert dsa.question_count >= 6

    started = start_interview(
        InterviewStartRequest(
            domain_id=dsa.id,
            topic="All Topics",
            difficulty="Beginner",
            total_questions=3,
            duration_minutes=15,
            mode="Adaptive",
        ),
        db=db_session,
        current_student=student,
    )
    session_id = started.session.id
    q1 = started.current_question

    # Submit a weak answer to trigger Beginner reinforcement & weak-topic roadmap
    eval1 = submit_interview_answer(
        session_id=session_id,
        payload=SubmitAnswerRequest(
            question_id=q1.id,
            answer_text="Not sure how arrays resize.",
            hints_used=1,
            time_taken_seconds=45,
            evaluation_mode="rule_based",
        ),
        db=db_session,
        current_student=student,
    )
    assert eval1.score < 6.0
    assert eval1.has_more_questions is True

    # Advance to question 2 (must not repeat q1)
    q2_resp = get_next_interview_question(
        session_id=session_id, db=db_session, current_student=student
    )
    assert q2_resp.question_number == 2
    assert q2_resp.current_question.id != q1.id

    # Submit strong code answer for question 2 -> should evaluate code cleanly
    eval2 = submit_interview_answer(
        session_id=session_id,
        payload=SubmitAnswerRequest(
            question_id=q2_resp.current_question.id,
            answer_text=(
                "def search(nums, target):\n"
                "    left, right = 0, len(nums) - 1\n"
                "    while left <= right:\n"
                "        mid = left + (right - left) // 2\n"
                "        if nums[mid] == target:\n"
                "            return mid\n"
                "        if nums[mid] < target:\n"
                "            left = mid + 1\n"
                "        else:\n"
                "            right = mid - 1\n"
                "    return -1\n"
            ),
            hints_used=0,
            time_taken_seconds=60,
            evaluation_mode="rule_based",
            programming_language="Python",
        ),
        db=db_session,
        current_student=student,
    )
    assert eval2.evaluation_method == "rule_based"
    assert eval2.score >= 7.5

    # End session & verify performance report + dashboard weak topic + roadmap
    ended = end_interview_session(
        session_id=session_id, db=db_session, current_student=student
    )
    assert ended.status == "completed"
    assert ended.answered_count == 2

    report = get_performance_report(
        session_id=session_id, db=db_session, current_student=student
    )
    assert report.answered_count == 2
    assert len(report.question_results) == 2
    assert len(report.weak_topics) >= 1
    assert len(report.improvement_suggestions) >= 1

    dash = get_student_dashboard(db=db_session, current_student=student)
    assert dash.total_interviews_completed == 1
    assert len(dash.weak_topics) >= 1
    assert len(dash.recommended_topics) >= 1
