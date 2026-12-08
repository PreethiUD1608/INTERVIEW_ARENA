"""Pydantic schemas for technical domains and question bank entries."""

from typing import List

from pydantic import BaseModel, ConfigDict


class DomainResponse(BaseModel):
    """Domain catalog item with available topics and question count."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str
    topics: List[str]
    question_count: int = 0


class QuestionPublicResponse(BaseModel):
    """Question payload delivered to an active interview session (hides sample answer)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    domain_id: int
    topic: str
    difficulty: str
    question_text: str
    hints: List[str]
    source: str
