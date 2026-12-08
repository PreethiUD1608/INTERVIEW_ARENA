"""Non-repeating question selection helper scoped by domain, topic, and difficulty."""

from typing import Iterable, Optional

from sqlalchemy.orm import Session

from app.models.question import Question


def select_question_for_session(
    db: Session,
    domain_id: int,
    difficulty: str,
    topic: Optional[str] = None,
    exclude_ids: Iterable[int] = (),
) -> Optional[Question]:
    """Select the next non-repeating question with graceful fallback within the domain."""
    excluded = list(set(exclude_ids))
    normalized_topic = (topic or "").strip()
    use_topic_filter = bool(normalized_topic) and normalized_topic.lower() != "all topics"

    def _query_one(filter_topic: bool, filter_difficulty: bool) -> Optional[Question]:
        query = db.query(Question).filter(Question.domain_id == domain_id)
        if excluded:
            query = query.filter(~Question.id.in_(excluded))
        if filter_topic and use_topic_filter:
            query = query.filter(Question.topic == normalized_topic)
        if filter_difficulty:
            query = query.filter(Question.difficulty == difficulty)
        return query.order_by(Question.id.asc()).first()

    # Priority: exact (topic + difficulty) -> domain + difficulty -> domain + topic -> any in domain
    return (
        _query_one(filter_topic=True, filter_difficulty=True)
        or _query_one(filter_topic=False, filter_difficulty=True)
        or _query_one(filter_topic=True, filter_difficulty=False)
        or _query_one(filter_topic=False, filter_difficulty=False)
    )
