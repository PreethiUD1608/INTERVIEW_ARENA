"""Student performance dashboard and post-interview report endpoints."""

from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_student
from app.db.session import get_db
from app.models.analytics import LearningRecommendation, Performance
from app.models.domain import Domain
from app.models.interview import InterviewSession, StudentAnswer
from app.models.question import Question
from app.models.student import Student
from app.schemas.interview import InterviewHistoryItem, InterviewSessionResponse
from app.schemas.performance import (
    DashboardResponse,
    DomainPerformanceItem,
    PerformanceReportResponse,
    RecommendedTopicItem,
    ReportQuestionItem,
    StreakDayItem,
)
from app.schemas.student import StudentResponse
from app.services.roadmap_service import (
    STRONG_TOPIC_THRESHOLD,
    TOPIC_PREREQUISITES,
    WEAK_TOPIC_THRESHOLD,
)
from app.services.streak_service import (
    get_weekly_streak_activity,
    touch_student_streak,
)

router = APIRouter(prefix="/performance", tags=["Performance"])


@router.get("/dashboard", response_model=DashboardResponse)
def get_student_dashboard(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> DashboardResponse:
    """Aggregate student KPIs, domain-wise scores, recent attempts, and recommendations."""
    current_student = touch_student_streak(db, current_student)
    weekly_streak = [
        StreakDayItem(**day)
        for day in get_weekly_streak_activity(db, current_student)
    ]

    sessions = (
        db.query(InterviewSession, Domain.name)
        .join(Domain, InterviewSession.domain_id == Domain.id)
        .filter(InterviewSession.student_id == current_student.id)
        .order_by(InterviewSession.started_at.desc(), InterviewSession.id.desc())
        .all()
    )

    completed_sessions = [
        (s, d_name) for s, d_name in sessions if s.status == "completed"
    ]
    scored_values = [
        s.overall_score for s, _ in completed_sessions if s.overall_score is not None
    ]
    average_score = (
        round(sum(scored_values) / len(scored_values), 2) if scored_values else 0.0
    )

    total_questions_answered = (
        db.query(StudentAnswer)
        .join(InterviewSession, StudentAnswer.session_id == InterviewSession.id)
        .filter(InterviewSession.student_id == current_student.id)
        .count()
    )

    domain_buckets: Dict[int, Dict[str, object]] = {}
    for session, domain_name in completed_sessions:
        if session.overall_score is None:
            continue
        bucket = domain_buckets.setdefault(
            session.domain_id,
            {"name": domain_name, "scores": []},
        )
        bucket["scores"].append(session.overall_score)

    perf_rows = (
        db.query(Performance, Domain.name)
        .join(Domain, Performance.domain_id == Domain.id)
        .filter(Performance.student_id == current_student.id)
        .all()
    )
    if not domain_buckets:
        for perf, domain_name in perf_rows:
            bucket = domain_buckets.setdefault(
                perf.domain_id,
                {"name": domain_name, "scores": []},
            )
            bucket["scores"].append(perf.average_score)

    domain_performance: List[DomainPerformanceItem] = []
    strongest_domain = None
    best_domain_avg = -1.0
    for domain_id, info in domain_buckets.items():
        scores: List[float] = info["scores"]  # type: ignore[assignment]
        avg = round(sum(scores) / len(scores), 2)
        domain_name = str(info["name"])
        domain_performance.append(
            DomainPerformanceItem(
                domain_id=domain_id,
                domain_name=domain_name,
                attempts_count=len(scores),
                average_score=avg,
            )
        )
        if avg > best_domain_avg:
            best_domain_avg = avg
            strongest_domain = domain_name

    weak_topics = [
        perf.topic for perf, _ in perf_rows if perf.is_weak_topic
    ]

    recent_attempts: List[InterviewHistoryItem] = []
    for session, domain_name in sessions[:5]:
        answered_count = (
            db.query(StudentAnswer)
            .filter(StudentAnswer.session_id == session.id)
            .count()
        )
        recent_attempts.append(
            InterviewHistoryItem(
                id=session.id,
                domain_id=session.domain_id,
                domain_name=domain_name,
                topic=session.topic,
                difficulty=session.difficulty,
                mode=session.mode,
                total_questions=session.total_questions,
                answered_count=answered_count,
                status=session.status,
                overall_score=session.overall_score,
                started_at=session.started_at,
                ended_at=session.ended_at,
            )
        )

    rec_rows = (
        db.query(LearningRecommendation, Domain.name)
        .join(Domain, LearningRecommendation.domain_id == Domain.id)
        .filter(LearningRecommendation.student_id == current_student.id)
        .order_by(LearningRecommendation.created_at.desc())
        .limit(5)
        .all()
    )
    recommended_topics = [
        RecommendedTopicItem(
            id=rec.id,
            domain_id=rec.domain_id,
            domain_name=domain_name,
            weak_topic=rec.weak_topic,
            recommended_topics=rec.recommended_topics or [],
            recommended_difficulty=rec.recommended_difficulty,
            action_plan=rec.action_plan,
        )
        for rec, domain_name in rec_rows
    ]

    return DashboardResponse(
        student=StudentResponse.model_validate(current_student),
        total_interviews_completed=len(completed_sessions),
        total_questions_answered=total_questions_answered,
        average_score=average_score,
        strongest_domain=strongest_domain,
        weak_topics=weak_topics,
        weekly_streak=weekly_streak,
        recent_attempts=recent_attempts,
        domain_performance=domain_performance,
        recommended_topics=recommended_topics,
    )


@router.get("/report/{session_id}", response_model=PerformanceReportResponse)
def get_performance_report(
    session_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
) -> PerformanceReportResponse:
    """Return a detailed post-interview report and next-session recommendation."""
    row = (
        db.query(InterviewSession, Domain.name)
        .join(Domain, InterviewSession.domain_id == Domain.id)
        .filter(
            InterviewSession.id == session_id,
            InterviewSession.student_id == current_student.id,
        )
        .first()
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview report not found.",
        )
    session, domain_name = row

    answer_rows = (
        db.query(StudentAnswer, Question)
        .join(Question, StudentAnswer.question_id == Question.id)
        .filter(StudentAnswer.session_id == session.id)
        .order_by(StudentAnswer.question_order.asc())
        .all()
    )

    question_results: List[ReportQuestionItem] = []
    topic_scores: Dict[str, List[float]] = {}
    for ans, q in answer_rows:
        topic_scores.setdefault(q.topic, []).append(ans.score)
        question_results.append(
            ReportQuestionItem(
                question_order=ans.question_order,
                question_id=q.id,
                topic=q.topic,
                difficulty=q.difficulty,
                question_text=q.question_text,
                answer_text=ans.answer_text,
                hints_used=ans.hints_used,
                time_taken_seconds=ans.time_taken_seconds,
                score=ans.score,
                correctness=ans.correctness,
                completeness=ans.completeness,
                strengths=ans.strengths or [],
                weaknesses=ans.weaknesses or [],
                missing_concepts=ans.missing_concepts or [],
                suggested_answer=ans.suggested_answer or q.sample_answer,
                evaluation_method=ans.evaluation_method,
            )
        )

    answered_count = len(question_results)
    overall_score = (
        session.overall_score
        if session.overall_score is not None
        else (
            round(sum(item.score for item in question_results) / answered_count, 2)
            if answered_count
            else 0.0
        )
    )
    avg_correctness = (
        round(
            sum(item.correctness for item in question_results) / answered_count, 2
        )
        if answered_count
        else 0.0
    )
    avg_completeness = (
        round(
            sum(item.completeness for item in question_results) / answered_count, 2
        )
        if answered_count
        else 0.0
    )

    strong_topics: List[str] = []
    weak_topics: List[str] = []
    for topic, scores in topic_scores.items():
        avg_t = sum(scores) / len(scores)
        if avg_t >= STRONG_TOPIC_THRESHOLD:
            strong_topics.append(topic)
        elif avg_t < WEAK_TOPIC_THRESHOLD:
            weak_topics.append(topic)

    domain_sessions = (
        db.query(InterviewSession.overall_score)
        .filter(
            InterviewSession.student_id == current_student.id,
            InterviewSession.domain_id == session.domain_id,
            InterviewSession.status == "completed",
            InterviewSession.overall_score.isnot(None),
        )
        .all()
    )
    domain_scores = [row[0] for row in domain_sessions if row[0] is not None]
    domain_avg = (
        round(sum(domain_scores) / len(domain_scores), 2)
        if domain_scores
        else overall_score
    )

    suggestions: List[str] = []
    for wt in weak_topics:
        prereqs = TOPIC_PREREQUISITES.get(wt, [wt])
        suggestions.append(
            f"Revisit {wt} foundations ({', '.join(prereqs)}) before attempting harder questions."
        )
    missing_pool: List[str] = []
    for item in question_results:
        for mc in item.missing_concepts:
            if mc not in missing_pool:
                missing_pool.append(mc)
    if missing_pool:
        suggestions.append(
            f"Review missing concepts highlighted in feedback: {', '.join(missing_pool[:4])}."
        )
    if not suggestions:
        suggestions.append(
            "Great conceptual clarity! Challenge yourself with Timed or Advanced mode next."
        )

    if weak_topics:
        next_rec = {
            "domain_id": session.domain_id,
            "domain_name": domain_name,
            "topic": weak_topics[0],
            "difficulty": "Beginner",
            "mode": "Practice",
            "reason": f"Reinforce weak topic '{weak_topics[0]}' before advancing.",
        }
    elif overall_score >= 8.0 and session.difficulty != "Advanced":
        next_diff = "Intermediate" if session.difficulty == "Beginner" else "Advanced"
        next_rec = {
            "domain_id": session.domain_id,
            "domain_name": domain_name,
            "topic": session.topic,
            "difficulty": next_diff,
            "mode": "Adaptive",
            "reason": f"High score ({overall_score}/10) — step up to {next_diff}.",
        }
    else:
        next_rec = {
            "domain_id": session.domain_id,
            "domain_name": domain_name,
            "topic": session.topic,
            "difficulty": session.difficulty,
            "mode": "Timed",
            "reason": "Build speed and precision under Timed Pressure Mode.",
        }

    return PerformanceReportResponse(
        session=InterviewSessionResponse(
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
            overall_score=overall_score,
            started_at=session.started_at,
            ended_at=session.ended_at,
        ),
        overall_score=overall_score,
        average_correctness=avg_correctness,
        average_completeness=avg_completeness,
        answered_count=answered_count,
        domain_average_score=domain_avg,
        strong_topics=strong_topics,
        weak_topics=weak_topics,
        improvement_suggestions=suggestions,
        recommended_next_session=next_rec,
        question_results=question_results,
    )
