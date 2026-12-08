"""Deterministic rule-based answer evaluator for conceptual and coding answers."""

import re
from typing import Any, Dict, List, Optional

from app.models.question import Question

TOKEN_RE = re.compile(r"[a-z0-9]+")
CODE_SIGNAL_RE = re.compile(
    r"\b(def|class|function|return|for|while|if|else|elif|int|void|const|let|var|public|vector|unordered_map|HashMap)\b"
)
STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "of",
    "to",
    "in",
    "on",
    "for",
    "with",
    "is",
    "are",
    "be",
    "that",
    "this",
    "it",
    "as",
    "by",
    "from",
    "when",
    "how",
    "what",
    "why",
    "into",
    "than",
    "can",
    "vs",
}


def _tokenize(text: str) -> set[str]:
    return {
        tok
        for tok in TOKEN_RE.findall(text.lower())
        if len(tok) > 1 and tok not in STOPWORDS
    }


def _evaluate_code_submission(
    question: Question,
    code_text: str,
    programming_language: Optional[str],
    hints_used: int,
) -> Dict[str, Any]:
    lang_label = programming_language or "Code"
    code_lower = code_text.lower()
    code_tokens = _tokenize(code_text)
    lines = [ln for ln in code_text.splitlines() if ln.strip()]

    has_fn = any(
        sig in code_lower
        for sig in ("def ", "function ", "class ", "int ", "void ", "public ", "=>")
    )
    has_loop_or_rec = any(kw in code_lower for kw in ("for ", "for(", "while ", "while("))
    has_branch = "if " in code_lower or "if(" in code_lower
    has_return = "return" in code_lower

    structure_checks = [has_fn, has_loop_or_rec or has_branch, has_return, len(lines) >= 3]
    structure_ratio = sum(1 for ok in structure_checks if ok) / len(structure_checks)

    keywords: List[str] = list(question.expected_keywords or [])
    matched_keywords = [
        kw
        for kw in keywords
        if kw.lower() in code_lower or (_tokenize(kw) and _tokenize(kw).issubset(code_tokens))
    ]
    missing_keywords = [kw for kw in keywords if kw not in matched_keywords]
    keyword_ratio = len(matched_keywords) / len(keywords) if keywords else 0.5

    components: List[str] = list(question.expected_components or [])
    matched_components = []
    missing_components = []
    for comp in components:
        comp_tokens = _tokenize(comp)
        if not comp_tokens:
            continue
        overlap = len(comp_tokens & code_tokens) / len(comp_tokens)
        if overlap >= 0.25:
            matched_components.append(comp)
        else:
            missing_components.append(comp)
    component_ratio = (
        len(matched_components) / len(components) if components else keyword_ratio
    )

    correctness = round(
        min(10.0, max(0.0, (0.45 * keyword_ratio + 0.35 * structure_ratio + 0.20 * component_ratio) * 10.0)),
        1,
    )
    completeness = round(
        min(10.0, max(0.0, (0.50 * structure_ratio + 0.50 * max(component_ratio, keyword_ratio)) * 10.0)),
        1,
    )
    hint_penalty = min(hints_used * 0.4, 1.6)
    final_score = round(
        max(0.0, min(10.0, (0.55 * correctness + 0.45 * completeness) - hint_penalty)),
        1,
    )

    strengths: List[str] = [f"Submitted structured {lang_label} code ({len(lines)} lines)."]
    if has_fn and has_return:
        strengths.append("Defined a callable function with explicit return handling.")
    if matched_keywords:
        strengths.append(f"Used relevant algorithmic patterns/tokens: {', '.join(matched_keywords[:4])}.")

    weaknesses: List[str] = []
    if not has_return:
        weaknesses.append("Ensure your function explicitly returns the expected result.")
    if not has_branch:
        weaknesses.append("Add boundary/edge-case checks (e.g., empty input or base case).")
    if missing_keywords:
        weaknesses.append(f"Consider algorithmic elements: {', '.join(missing_keywords[:3])}.")
    if hints_used > 0:
        weaknesses.append(f"Used {hints_used} progressive hint(s).")
    if not weaknesses:
        weaknesses.append("Double-check edge cases and time/space complexity annotations.")

    return {
        "score": final_score,
        "correctness": correctness,
        "completeness": completeness,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "missing_concepts": (missing_components or missing_keywords)[:5],
        "suggested_answer": question.sample_answer,
        "evaluation_method": "rule_based",
    }


def evaluate_answer_rule_based(
    question: Question,
    answer_text: str,
    hints_used: int = 0,
    programming_language: Optional[str] = None,
) -> Dict[str, Any]:
    """Evaluate a student's conceptual or code answer using deterministic rules."""
    cleaned = answer_text.strip()
    if not cleaned:
        return {
            "score": 0.0,
            "correctness": 0.0,
            "completeness": 0.0,
            "strengths": [],
            "weaknesses": ["No answer was submitted."],
            "missing_concepts": list(question.expected_components or []),
            "suggested_answer": question.sample_answer,
            "evaluation_method": "rule_based",
        }

    is_coding = bool(programming_language) or (
        question.question_text.startswith("Coding Problem")
        and bool(CODE_SIGNAL_RE.search(cleaned))
    )
    if is_coding:
        return _evaluate_code_submission(
            question=question,
            code_text=cleaned,
            programming_language=programming_language,
            hints_used=hints_used,
        )

    answer_lower = cleaned.lower()
    answer_tokens = _tokenize(cleaned)

    keywords: List[str] = list(question.expected_keywords or [])
    matched_keywords: List[str] = []
    missing_keywords: List[str] = []
    for kw in keywords:
        kw_lower = kw.lower()
        kw_tokens = _tokenize(kw_lower)
        if kw_lower in answer_lower or (
            kw_tokens and kw_tokens.issubset(answer_tokens)
        ):
            matched_keywords.append(kw)
        else:
            missing_keywords.append(kw)

    keyword_ratio = len(matched_keywords) / len(keywords) if keywords else 0.5

    components: List[str] = list(question.expected_components or [])
    matched_components: List[str] = []
    missing_components: List[str] = []
    for comp in components:
        comp_tokens = _tokenize(comp)
        if not comp_tokens:
            continue
        overlap = len(comp_tokens & answer_tokens) / len(comp_tokens)
        if overlap >= 0.35:
            matched_components.append(comp)
        else:
            missing_components.append(comp)

    component_ratio = (
        len(matched_components) / len(components) if components else keyword_ratio
    )

    word_count = len(cleaned.split())
    depth_bonus = min(word_count / 35.0, 1.0)

    correctness = round(
        min(10.0, max(0.0, (0.65 * keyword_ratio + 0.35 * component_ratio) * 10.0)),
        1,
    )
    completeness = round(
        min(10.0, max(0.0, (0.75 * component_ratio + 0.25 * depth_bonus) * 10.0)),
        1,
    )

    raw_score = 0.55 * correctness + 0.45 * completeness
    hint_penalty = min(hints_used * 0.4, 1.6)
    final_score = round(max(0.0, min(10.0, raw_score - hint_penalty)), 1)

    strengths: List[str] = []
    if matched_keywords:
        strengths.append(f"Covered key concepts: {', '.join(matched_keywords[:4])}.")
    if matched_components:
        strengths.append(f"Addressed: {matched_components[0]}")
    if word_count >= 25:
        strengths.append("Provided a structured, detailed explanation.")
    if not strengths:
        strengths.append("Attempted the problem with relevant domain context.")

    weaknesses: List[str] = []
    if word_count < 15:
        weaknesses.append(
            "Response is too brief; elaborate on the underlying mechanism and trade-offs."
        )
    if missing_keywords:
        weaknesses.append(
            f"Missing core terminology such as {', '.join(missing_keywords[:3])}."
        )
    if hints_used > 0:
        weaknesses.append(
            f"Relied on {hints_used} progressive hint(s), reducing independence score."
        )
    if not weaknesses:
        weaknesses.append("Minor room to sharpen edge-case or complexity details.")

    missing_concepts = missing_components or missing_keywords

    return {
        "score": final_score,
        "correctness": correctness,
        "completeness": completeness,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "missing_concepts": missing_concepts[:5],
        "suggested_answer": question.sample_answer,
        "evaluation_method": "rule_based",
    }
