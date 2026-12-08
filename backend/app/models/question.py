"""Question ORM model for predefined and AI-generated interview prompts."""

from datetime import datetime
from typing import List

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Question(Base):
    """Technical interview question with evaluation rubric and progressive hints."""

    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    domain_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("domains.id", ondelete="CASCADE"), index=True, nullable=False
    )
    topic: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    expected_keywords: Mapped[List[str]] = mapped_column(
        JSON, nullable=False, default=list
    )
    expected_components: Mapped[List[str]] = mapped_column(
        JSON, nullable=False, default=list
    )
    hints: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    sample_answer: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(20), nullable=False, default="bank")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    domain = relationship("Domain", back_populates="questions")
    answers = relationship("StudentAnswer", back_populates="question")
