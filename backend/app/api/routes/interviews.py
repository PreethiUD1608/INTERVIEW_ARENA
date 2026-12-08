"""Interview session lifecycle: start, restore, submit answer, next question, end, and history."""

from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_student
from app.db.session import get_db
from app.models.domain import Domain
from app.models.interview import InterviewSession, StudentAnswer
from app.models.question import Question
from app.models.student import Student
from app.schemas.domain import QuestionPublicResponse
from app.schemas.interview import (
    AnswerEvaluationResponse,
    EndInterviewResponse,
    InterviewHistoryItem,
    InterviewSessionResponse,
    InterviewStartRequest,
    InterviewStartResponse,
    NextQuestionResponse,
    SubmitAnswerRequest,
)
from app.seed.question_bank import seed_domains_and_questions
from app.services.adaptive_engine import choose_next_question, compute_next_difficulty
from app.services.ai_evaluator import evaluate_answer
from app.services.question_generator import generate_and_store_question
from app.services.question_selector import select_question_for_session
from app.services.roadmap_service import update_student_performance_and_roadmap
from app.services.streak_service import touch_student_streak

router = APIRouter(prefix="/interviews", tags=["Interviews"])


def _to_session_response(
    session: InterviewSession, domain_name: str
) -> InterviewSessionResponse:
    return InterviewSessionResponse(
        id=session.id,
        domain_id=session.domain_id,
        domain_name=domain_name,
        topic=session.topic,
        difficulty=session.difficulty,
        current_difficulty=session.current_difficulty,
        mode=session.mode,
        total_questions=session.total_questions,
        duration_minutes=session.duration_minutes,
        status=session.status,
        overall_score=session.overall_score,
        started_at=session.started_at,
        ended_at=session.ended_at,
    )


def _get_owned_session(
    db: Session, session_id: int, student_id: int
) -> tuple[InterviewSession, str]:
    row = (
        db.query(InterviewSession, Domain.name)
        .join(Domain, InterviewSession.domain_id == Domain.id)
        .filter(
            InterviewSession.id == session_id,
            InterviewSession.student_id == student_id,
        )
        .first()
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found.",
        )
    return row


@router.post(
    "/start",
    response_model=InterviewStartResponse,
    status_code=status.HTTP_201_CREATED,
)
def start_interview(
    payload: InterviewStartRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> InterviewStartResponse:
    """Create a configured interview session and deliver the first question."""
    if db.query(Domain.id).first() is None:
        seed_domains_and_questions(db)

    domain = db.query(Domain).filter(Domain.id == payload.domain_id).first()
    if domain is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Selected technical domain was not found.",
        )

    first_question = select_question_for_session(
        db=db,
        domain_id=domain.id,
        difficulty=payload.difficulty,
        topic=payload.topic,
    )
    if first_question is None:
        first_question = generate_and_store_question(
            db=db,
            domain=domain,
            difficulty=payload.difficulty,
            topic=payload.topic,
        )
    if first_question is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No questions are available yet for the selected domain.",
        )

    session = InterviewSession(
        student_id=current_student.id,
        domain_id=domain.id,
        topic=payload.topic.strip() or "All Topics",
        difficulty=payload.difficulty,
        current_difficulty=payload.difficulty,
        mode=payload.mode,
        total_questions=payload.total_questions,
        duration_minutes=payload.duration_minutes,
        status="in_progress",
        asked_question_ids=[first_question.id],
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    touch_student_streak(db, current_student)

    return InterviewStartResponse(
        session=_to_session_response(session, domain.name),
        current_question=QuestionPublicResponse.model_validate(first_question),
        question_number=1,
        answered_question_ids=[],
        latest_evaluation=None,
    )


@router.post("/{session_id}/submit-answer", response_model=AnswerEvaluationResponse)
def submit_interview_answer(
    session_id: int,
    payload: SubmitAnswerRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> AnswerEvaluationResponse:
    """Persist a student's answer and return structured rule/AI evaluation."""
    session, _ = _get_owned_session(db, session_id, current_student.id)
    if session.status == "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This interview session has already been completed.",
        )

    asked_ids = list(session.asked_question_ids or [])
    if payload.question_id not in asked_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Submitted question does not belong to this active session.",
        )

    existing_answer = (
        db.query(StudentAnswer)
        .filter(
            StudentAnswer.session_id == session.id,
            StudentAnswer.question_id == payload.question_id,
        )
        .first()
    )
    if existing_answer is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Answer has already been submitted for this question.",
        )

    question = db.query(Question).filter(Question.id == payload.question_id).first()
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found.",
        )

    domain = db.query(Domain).filter(Domain.id == session.domain_id).first()
    eval_data = evaluate_answer(
        question=question,
        answer_text=payload.answer_text,
        hints_used=payload.hints_used,
        prefer_ai=(payload.evaluation_mode != "rule_based"),
        programming_language=payload.programming_language,
        is_coding=bool(domain and domain.slug == "dsa"),
    )

    question_order = asked_ids.index(question.id) + 1
    answer_row = StudentAnswer(
        session_id=session.id,
        question_id=question.id,
        question_order=question_order,
        answer_text=payload.answer_text.strip(),
        hints_used=payload.hints_used,
        time_taken_seconds=payload.time_taken_seconds,
        score=eval_data["score"],
        correctness=eval_data["correctness"],
        completeness=eval_data["completeness"],
        strengths=eval_data["strengths"],
        weaknesses=eval_data["weaknesses"],
        missing_concepts=eval_data["missing_concepts"],
        suggested_answer=eval_data["suggested_answer"],
        evaluation_method=eval_data["evaluation_method"],
    )
    db.add(answer_row)
    db.commit()
    db.refresh(answer_row)

    has_more = len(asked_ids) < session.total_questions
    adaptive_preview = None
    if session.mode == "Adaptive" and has_more:
        _, adaptive_preview = compute_next_difficulty(
            session.current_difficulty, answer_row.score
        )

    return AnswerEvaluationResponse(
        answer_id=answer_row.id,
        question_id=question.id,
        score=answer_row.score,
        correctness=answer_row.correctness,
        completeness=answer_row.completeness,
        strengths=answer_row.strengths,
        weaknesses=answer_row.weaknesses,
        missing_concepts=answer_row.missing_concepts,
        suggested_answer=answer_row.suggested_answer,
        evaluation_method=answer_row.evaluation_method,
        has_more_questions=has_more,
        adaptive_preview=adaptive_preview,
    )


@router.post("/{session_id}/next-question", response_model=NextQuestionResponse)
def get_next_interview_question(
    session_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> NextQuestionResponse:
    """Select and return the next non-repeating question using adaptive logic."""
    session, domain_name = _get_owned_session(db, session_id, current_student.id)
    if session.status == "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot fetch next question for a completed session.",
        )

    asked_ids = list(session.asked_question_ids or [])
    if len(asked_ids) >= session.total_questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="All configured questions for this session have been delivered.",
        )

    domain = db.query(Domain).filter(Domain.id == session.domain_id).first()
    if domain is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session domain no longer exists.",
        )

    last_answer = (
        db.query(StudentAnswer)
        .filter(StudentAnswer.session_id == session.id)
        .order_by(StudentAnswer.question_order.desc())
        .first()
    )
    last_score = last_answer.score if last_answer else None

    next_q, _, adaptation_note = choose_next_question(
        db=db,
        session=session,
        domain=domain,
        last_score=last_score,
    )
    if next_q is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No remaining unique questions available in this domain.",
        )

    asked_ids.append(next_q.id)
    session.asked_question_ids = asked_ids
    db.commit()
    db.refresh(session)

    return NextQuestionResponse(
        session=_to_session_response(session, domain_name),
        current_question=QuestionPublicResponse.model_validate(next_q),
        question_number=len(asked_ids),
        adaptation_note=adaptation_note,
    )


@router.post("/{session_id}/end", response_model=EndInterviewResponse)
def end_interview_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> EndInterviewResponse:
    """Finalize an interview session, compute overall score, and update roadmaps."""
    session, _ = _get_owned_session(db, session_id, current_student.id)

    answers = (
        db.query(StudentAnswer)
        .filter(StudentAnswer.session_id == session.id)
        .order_by(StudentAnswer.question_order.asc())
        .all()
    )

    if session.status != "completed":
        overall_score = (
            round(sum(a.score for a in answers) / len(answers), 2)
            if answers
            else 0.0
        )
        session.overall_score = overall_score
        session.status = "completed"
        session.ended_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(session)

        update_student_performance_and_roadmap(db=db, session=session, answers=answers)

    return EndInterviewResponse(
        session_id=session.id,
        status=session.status,
        overall_score=session.overall_score or 0.0,
        answered_count=len(answers),
    )


@router.get("/history", response_model=List[InterviewHistoryItem])
def get_interview_history(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> List[InterviewHistoryItem]:
    """Return all interview sessions for the authenticated student."""
    rows = (
        db.query(InterviewSession, Domain.name)
        .join(Domain, InterviewSession.domain_id == Domain.id)
        .filter(InterviewSession.student_id == current_student.id)
        .order_by(InterviewSession.started_at.desc(), InterviewSession.id.desc())
        .all()
    )

    session_ids = [session.id for session, _ in rows]
    answer_counts = {}
    if session_ids:
        answer_counts = dict(
            db.query(StudentAnswer.session_id, func.count(StudentAnswer.id))
            .filter(StudentAnswer.session_id.in_(session_ids))
            .group_by(StudentAnswer.session_id)
            .all()
        )

    return [
        InterviewHistoryItem(
            id=session.id,
            domain_id=session.domain_id,
            domain_name=domain_name,
            topic=session.topic,
            difficulty=session.difficulty,
            mode=session.mode,
            total_questions=session.total_questions,
            answered_count=answer_counts.get(session.id, 0),
            status=session.status,
            overall_score=session.overall_score,
            started_at=session.started_at,
            ended_at=session.ended_at,
        )
        for session, domain_name in rows
    ]


@router.get("/{session_id}", response_model=InterviewStartResponse)
def get_interview_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> InterviewStartResponse:
    """Restore an existing interview session and its current active question."""
    session, domain_name = _get_owned_session(db, session_id, current_student.id)
    asked_ids = list(session.asked_question_ids or [])
    if not asked_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session does not have an active question.",
        )

    current_q_id = asked_ids[-1]
    current_q = db.query(Question).filter(Question.id == current_q_id).first()
    if current_q is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active question for this session was not found.",
        )

    answers = (
        db.query(StudentAnswer)
        .filter(StudentAnswer.session_id == session.id)
        .all()
    )
    answered_ids = [a.question_id for a in answers]
    latest_eval = None
    matching_answer = next((a for a in answers if a.question_id == current_q_id), None)
    if matching_answer is not None:
        has_more = len(asked_ids) < session.total_questions
        adaptive_preview = None
        if session.mode == "Adaptive" and has_more:
            _, adaptive_preview = compute_next_difficulty(
                session.current_difficulty, matching_answer.score
            )
        latest_eval = AnswerEvaluationResponse(
            answer_id=matching_answer.id,
            question_id=matching_answer.question_id,
            score=matching_answer.score,
            correctness=matching_answer.correctness,
            completeness=matching_answer.completeness,
            strengths=matching_answer.strengths,
            weaknesses=matching_answer.weaknesses,
            missing_concepts=matching_answer.missing_concepts,
            suggested_answer=matching_answer.suggested_answer,
            evaluation_method=matching_answer.evaluation_method,
            has_more_questions=has_more,
            adaptive_preview=adaptive_preview,
        )

    return InterviewStartResponse(
        session=_to_session_response(session, domain_name),
        current_question=QuestionPublicResponse.model_validate(current_q),
        question_number=len(asked_ids),
        answered_question_ids=answered_ids,
        latest_evaluation=latest_eval,
    )
