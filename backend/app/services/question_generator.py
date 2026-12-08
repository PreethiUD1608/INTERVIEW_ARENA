"""AI-assisted question generation service with PostgreSQL persistence."""

from typing import Iterable, List, Optional

from sqlalchemy.orm import Session

from app.models.domain import Domain
from app.models.question import Question
from app.services.ai_client import generate_structured_json, has_configured_ai_provider

GENERATOR_SYSTEM_PROMPT = """You are a technical interview question author.
Create one crisp, conceptual or problem-solving interview question for engineering students.
Return ONLY valid JSON with these exact keys:
{
  "topic": string,
  "question_text": string,
  "expected_keywords": [string, ...],
  "expected_components": [string, ...],
  "hints": [string, string],
  "sample_answer": string
}"""


def generate_and_store_question(
    db: Session,
    domain: Domain,
    difficulty: str,
    topic: Optional[str] = None,
    avoid_texts: Iterable[str] = (),
) -> Optional[Question]:
    """Generate a new question via LLM if configured, save it in DB, and return it."""
    if not has_configured_ai_provider():
        return None

    selected_topic = (
        topic
        if topic and topic.lower() != "all topics"
        else (domain.topics[0] if domain.topics else domain.name)
    )
    avoid_list = [t[:140] for t in list(avoid_texts)[-6:]]
    dsa_focus = (
        "This MUST be a practical coding problem (starting with 'Coding Problem — <Title>:') "
        "with an input/output example and target time/space complexity, NOT a theoretical comparison question. "
        "The sample_answer must be clean working code."
        if domain.slug == "dsa"
        else ""
    )
    user_prompt = (
        f"Domain: {domain.name}\n"
        f"Topic: {selected_topic}\n"
        f"Difficulty: {difficulty}\n"
        f"{dsa_focus}\n"
        f"Avoid repeating or paraphrasing these existing questions: {avoid_list}\n"
        "Provide 4-6 expected_keywords, 2-4 expected_components, 2 progressive hints, and a concise reference sample_answer."
    )

    data = generate_structured_json(
        system_prompt=GENERATOR_SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
    if not data or not str(data.get("question_text", "")).strip():
        return None

    question_text = str(data["question_text"]).strip()
    existing = (
        db.query(Question)
        .filter(
            Question.domain_id == domain.id,
            Question.question_text == question_text,
        )
        .first()
    )
    if existing is not None:
        return None

    def _clean_list(key: str, fallback: List[str]) -> List[str]:
        val = data.get(key)
        if isinstance(val, list):
            items = [str(x).strip() for x in val if str(x).strip()]
            return items if items else fallback
        return fallback

    question = Question(
        domain_id=domain.id,
        topic=str(data.get("topic") or selected_topic).strip()[:120],
        difficulty=difficulty,
        question_text=question_text,
        expected_keywords=_clean_list("expected_keywords", [selected_topic]),
        expected_components=_clean_list(
            "expected_components", ["Clear conceptual explanation with trade-offs"]
        ),
        hints=_clean_list(
            "hints",
            [f"Focus on core principles of {selected_topic}."],
        )[:3],
        sample_answer=str(
            data.get("sample_answer") or "Explain the core mechanism clearly."
        ).strip(),
        source="ai",
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return question
