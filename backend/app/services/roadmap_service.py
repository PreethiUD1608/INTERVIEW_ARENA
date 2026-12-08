"""Performance aggregation, weak topic detection, and learning roadmap service."""

from typing import Dict, List, Tuple

from sqlalchemy.orm import Session

from app.models.analytics import LearningRecommendation, Performance
from app.models.domain import Domain
from app.models.interview import InterviewSession, StudentAnswer
from app.models.question import Question

WEAK_TOPIC_THRESHOLD = 6.0
STRONG_TOPIC_THRESHOLD = 7.5

TOPIC_PREREQUISITES: Dict[str, List[str]] = {
    "Dynamic Programming": ["Arrays & Hashing", "Searching & Sorting", "Trees & Graphs"],
    "Trees & Graphs": ["Arrays & Hashing", "Searching & Sorting"],
    "Arrays & Hashing": ["Array Operations", "Searching & Sorting"],
    "Async I/O": ["Python Core", "REST APIs & FastAPI"],
    "ACID Transactions": ["Normalization", "Joins & Aggregations", "Indexing"],
    "Virtual Memory": ["Processes & Threads", "CPU Scheduling"],
    "Rate Limiting": ["SOLID Principles", "Caching Strategies"],
}


def update_student_performance_and_roadmap(
    db: Session,
    session: InterviewSession,
    answers: List[StudentAnswer],
) -> Tuple[List[str], List[str], List[str]]:
    """Update topic Performance rows and generate LearningRecommendation entries."""
    if not answers:
        return [], [], ["Complete at least one question to generate topic diagnostics."]

    domain = db.query(Domain).filter(Domain.id == session.domain_id).first()
    domain_topics = list(domain.topics or []) if domain else []

    question_ids = [ans.question_id for ans in answers]
    questions_by_id = {
        q.id: q for q in db.query(Question).filter(Question.id.in_(question_ids)).all()
    }

    topic_scores: Dict[str, List[float]] = {}
    for ans in answers:
        q = questions_by_id.get(ans.question_id)
        if q is None:
            continue
        topic_scores.setdefault(q.topic, []).append(ans.score)

    strong_topics: List[str] = []
    weak_topics: List[str] = []

    for topic, scores in topic_scores.items():
        session_avg = sum(scores) / len(scores)
        perf = (
            db.query(Performance)
            .filter(
                Performance.student_id == session.student_id,
                Performance.domain_id == session.domain_id,
                Performance.topic == topic,
            )
            .first()
        )
        if perf is None:
            perf = Performance(
                student_id=session.student_id,
                domain_id=session.domain_id,
                topic=topic,
                attempts_count=len(scores),
                average_score=round(session_avg, 2),
                is_weak_topic=session_avg < WEAK_TOPIC_THRESHOLD,
            )
            db.add(perf)
        else:
            total_attempts = perf.attempts_count + len(scores)
            combined_avg = (
                (perf.average_score * perf.attempts_count) + sum(scores)
            ) / total_attempts
            perf.attempts_count = total_attempts
            perf.average_score = round(combined_avg, 2)
            perf.is_weak_topic = perf.average_score < WEAK_TOPIC_THRESHOLD

        if session_avg >= STRONG_TOPIC_THRESHOLD:
            strong_topics.append(topic)
        elif session_avg < WEAK_TOPIC_THRESHOLD:
            weak_topics.append(topic)

    suggestions: List[str] = []
    # Refresh recommendations for weak topics detected in this domain
    for weak_topic in weak_topics:
        prereqs = TOPIC_PREREQUISITES.get(weak_topic)
        if not prereqs:
            # Recommend earlier topics in the domain plus the weak topic itself
            prereqs = [t for t in domain_topics if t != weak_topic][:2]
            prereqs.insert(0, weak_topic)

        rec_difficulty = "Beginner" if session.difficulty != "Beginner" else "Beginner"
        action_plan = (
            f"Strengthen fundamentals in {weak_topic} by practicing "
            f"{', '.join(prereqs)} at {rec_difficulty} difficulty before moving up."
        )
        suggestions.append(action_plan)

        existing_rec = (
            db.query(LearningRecommendation)
            .filter(
                LearningRecommendation.student_id == session.student_id,
                LearningRecommendation.domain_id == session.domain_id,
                LearningRecommendation.weak_topic == weak_topic,
            )
            .first()
        )
        if existing_rec is None:
            db.add(
                LearningRecommendation(
                    student_id=session.student_id,
                    domain_id=session.domain_id,
                    weak_topic=weak_topic,
                    recommended_topics=prereqs,
                    recommended_difficulty=rec_difficulty,
                    action_plan=action_plan,
                )
            )
        else:
            existing_rec.recommended_topics = prereqs
            existing_rec.recommended_difficulty = rec_difficulty
            existing_rec.action_plan = action_plan

    if not weak_topics:
        suggestions.append(
            "Strong performance across attempted topics! Try advancing to a higher difficulty or Timed Pressure Mode."
        )

    db.commit()
    return strong_topics, weak_topics, suggestions
