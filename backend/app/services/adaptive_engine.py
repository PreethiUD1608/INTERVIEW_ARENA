"""Adaptive interview engine for score-driven difficulty and topic selection."""

from typing import Optional, Tuple

from sqlalchemy.orm import Session

from app.models.analytics import Performance
from app.models.domain import Domain
from app.models.interview import InterviewSession
from app.models.question import Question
from app.services.question_generator import generate_and_store_question
from app.services.question_selector import select_question_for_session

DIFFICULTY_ORDER = ["Beginner", "Intermediate", "Advanced"]


def compute_next_difficulty(current_difficulty: str, last_score: Optional[float]) -> Tuple[str, str]:
    """Return (next_difficulty, reason) based on the student's previous score."""
    if last_score is None:
        return current_difficulty, "Maintained difficulty."

    idx = (
        DIFFICULTY_ORDER.index(current_difficulty)
        if current_difficulty in DIFFICULTY_ORDER
        else 0
    )

    if last_score >= 8.0:
        if idx < len(DIFFICULTY_ORDER) - 1:
            next_diff = DIFFICULTY_ORDER[idx + 1]
            return next_diff, f"Score {last_score}/10: stepped up to {next_diff}."
        return current_difficulty, f"Score {last_score}/10: maintained {current_difficulty}."

    if last_score >= 5.0:
        return current_difficulty, f"Score {last_score}/10: maintained {current_difficulty}."

    if idx > 0:
        next_diff = DIFFICULTY_ORDER[idx - 1]
        return next_diff, f"Score {last_score}/10: stepped down to {next_diff} for reinforcement."
    return current_difficulty, f"Score {last_score}/10: reinforcing {current_difficulty} fundamentals."


def choose_next_question(
    db: Session,
    session: InterviewSession,
    domain: Domain,
    last_score: Optional[float] = None,
) -> Tuple[Optional[Question], str, str]:
    """Select the next non-repeating question and update difficulty if Adaptive."""
    asked_ids = list(session.asked_question_ids or [])
    next_difficulty = session.current_difficulty
    adaptation_note = f"Mode {session.mode}: {next_difficulty}."
    target_topic = session.topic

    if session.mode == "Adaptive":
        next_difficulty, adaptation_note = compute_next_difficulty(
            session.current_difficulty, last_score
        )
        # On low score, prioritize student's weakest topic in this domain if All Topics
        if (
            last_score is not None
            and last_score < 5.0
            and session.topic.lower() == "all topics"
        ):
            weak_perf = (
                db.query(Performance)
                .filter(
                    Performance.student_id == session.student_id,
                    Performance.domain_id == domain.id,
                    Performance.is_weak_topic.is_(True),
                )
                .order_by(Performance.average_score.asc())
                .first()
            )
            if weak_perf is not None:
                target_topic = weak_perf.topic
                adaptation_note += f" Targeting weak topic: {target_topic}."

    # Try matching exact target in bank first
    question = select_question_for_session(
        db=db,
        domain_id=domain.id,
        difficulty=next_difficulty,
        topic=target_topic,
        exclude_ids=asked_ids,
    )

    # If exact difficulty/topic exhausted, try generating a fresh AI question before falling back
    if question is None or (
        question.difficulty != next_difficulty
        and next_difficulty in DIFFICULTY_ORDER
    ):
        existing_texts = [
            row[0]
            for row in db.query(Question.question_text)
            .filter(Question.id.in_(asked_ids))
            .all()
        ] if asked_ids else []
        ai_question = generate_and_store_question(
            db=db,
            domain=domain,
            difficulty=next_difficulty,
            topic=target_topic,
            avoid_texts=existing_texts,
        )
        if ai_question is not None and ai_question.id not in asked_ids:
            question = ai_question

    if question is None:
        question = select_question_for_session(
            db=db,
            domain_id=domain.id,
            difficulty=next_difficulty,
            topic="All Topics",
            exclude_ids=asked_ids,
        )

    session.current_difficulty = next_difficulty
    return question, next_difficulty, adaptation_note
