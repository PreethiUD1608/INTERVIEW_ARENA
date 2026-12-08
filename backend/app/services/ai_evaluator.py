"""AI-based answer evaluation service with automatic rule-based fallback."""

from typing import Any, Dict, List, Optional

from app.models.question import Question
from app.services.ai_client import generate_structured_json, has_configured_ai_provider
from app.services.rule_evaluator import evaluate_answer_rule_based

SYSTEM_PROMPT = """You are a strict, constructive senior technical interviewer.
Evaluate the student's answer against the question and expected criteria.
If the task is a coding problem, grade primarily on code correctness, algorithm efficiency (time/space complexity), edge cases, and clean implementation rather than prose length.
Return ONLY valid JSON with these exact keys:
{
  "score": number (0 to 10),
  "correctness": number (0 to 10),
  "completeness": number (0 to 10),
  "strengths": [string, ...],
  "weaknesses": [string, ...],
  "missing_concepts": [string, ...],
  "suggested_improved_answer": string
}"""


def _clamp_score(value: Any, default: float = 0.0) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    return round(max(0.0, min(10.0, num)), 1)


def _as_str_list(value: Any, fallback: List[str]) -> List[str]:
    if isinstance(value, list):
        cleaned = [str(item).strip() for item in value if str(item).strip()]
        return cleaned[:5] if cleaned else fallback
    return fallback


def evaluate_answer(
    question: Question,
    answer_text: str,
    hints_used: int = 0,
    prefer_ai: bool = True,
    programming_language: Optional[str] = None,
    is_coding: bool = False,
) -> Dict[str, Any]:
    """Evaluate a student response using AI if enabled, else rule-based scoring."""
    cleaned = answer_text.strip()
    if not cleaned or not prefer_ai or not has_configured_ai_provider():
        return evaluate_answer_rule_based(
            question=question,
            answer_text=answer_text,
            hints_used=hints_used,
            programming_language=programming_language,
        )

    lang_context = (
        f"Programming Language: {programming_language}\n"
        if programming_language
        else ""
    )
    coding_note = (
        f"This is a DSA coding problem. Provide `suggested_improved_answer` as clean {programming_language or 'Python'} code."
        if is_coding or programming_language
        else ""
    )

    user_prompt = (
        f"Topic: {question.topic} ({question.difficulty})\n"
        f"{lang_context}"
        f"Question: {question.question_text}\n"
        f"Expected Keywords: {', '.join(question.expected_keywords or [])}\n"
        f"Expected Components: {'; '.join(question.expected_components or [])}\n"
        f"Reference Answer: {question.sample_answer}\n"
        f"Hints Used: {hints_used}\n"
        f"Student Answer:\n{cleaned}\n\n"
        f"{coding_note} Grade fairly and apply a modest deduction if hints_used > 0."
    )

    ai_result = generate_structured_json(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
    if ai_result is None:
        return evaluate_answer_rule_based(
            question=question,
            answer_text=answer_text,
            hints_used=hints_used,
            programming_language=programming_language,
        )

    rule_baseline = evaluate_answer_rule_based(
        question=question,
        answer_text=answer_text,
        hints_used=hints_used,
        programming_language=programming_language,
    )
    correctness = _clamp_score(ai_result.get("correctness"), rule_baseline["correctness"])
    completeness = _clamp_score(
        ai_result.get("completeness"), rule_baseline["completeness"]
    )
    score = _clamp_score(
        ai_result.get("score"),
        round((correctness + completeness) / 2.0, 1),
    )

    suggested = str(
        ai_result.get("suggested_improved_answer")
        or ai_result.get("suggested_answer")
        or question.sample_answer
    ).strip()

    return {
        "score": score,
        "correctness": correctness,
        "completeness": completeness,
        "strengths": _as_str_list(
            ai_result.get("strengths"), rule_baseline["strengths"]
        ),
        "weaknesses": _as_str_list(
            ai_result.get("weaknesses"), rule_baseline["weaknesses"]
        ),
        "missing_concepts": _as_str_list(
            ai_result.get("missing_concepts"), rule_baseline["missing_concepts"]
        ),
        "suggested_answer": suggested,
        "evaluation_method": "ai",
    }
