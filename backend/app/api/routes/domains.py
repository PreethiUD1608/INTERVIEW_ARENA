"""Domain catalog and question bank query endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_student
from app.db.session import get_db
from app.models.domain import Domain
from app.models.question import Question
from app.models.student import Student
from app.schemas.domain import DomainResponse, QuestionPublicResponse
from app.seed.question_bank import seed_domains_and_questions

router = APIRouter(tags=["Domains & Questions"])


def _ensure_seeded(db: Session) -> None:
    if db.query(Domain.id).first() is None:
        seed_domains_and_questions(db)


@router.get("/domains", response_model=List[DomainResponse])
def list_domains(db: Session = Depends(get_db)) -> List[DomainResponse]:
    """List all supported technical domains with topic lists and question counts."""
    _ensure_seeded(db)
    counts = dict(
        db.query(Question.domain_id, func.count(Question.id))
        .group_by(Question.domain_id)
        .all()
    )
    domains = db.query(Domain).order_by(Domain.id.asc()).all()
    return [
        DomainResponse(
            id=domain.id,
            name=domain.name,
            slug=domain.slug,
            description=domain.description,
            topics=domain.topics or [],
            question_count=counts.get(domain.id, 0),
        )
        for domain in domains
    ]


@router.get("/questions", response_model=List[QuestionPublicResponse])
def list_questions(
    domain_id: Optional[int] = Query(default=None, gt=0),
    topic: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    _: Student = Depends(get_current_student),
) -> List[QuestionPublicResponse]:
    """List stored questions filtered optionally by domain, topic, and difficulty."""
    _ensure_seeded(db)
    query = db.query(Question)
    if domain_id is not None:
        query = query.filter(Question.domain_id == domain_id)
    if topic and topic.lower() != "all topics":
        query = query.filter(Question.topic == topic)
    if difficulty:
        query = query.filter(Question.difficulty == difficulty)

    questions = query.order_by(Question.id.asc()).all()
    return [QuestionPublicResponse.model_validate(q) for q in questions]
