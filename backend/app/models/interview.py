"""Interview session and student answer ORM models."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class InterviewSession(Base):
    """Represents a configured and executed mock interview attempt."""

    __tablename__ = "interview_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), index=True, nullable=False
    )
    domain_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("domains.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    topic: Mapped[str] = mapped_column(String(120), nullable=False, default="All Topics")
    difficulty: Mapped[str] = mapped_column(String(30), nullable=False)
    current_difficulty: Mapped[str] = mapped_column(String(30), nullable=False)
    mode: Mapped[str] = mapped_column(String(30), nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), index=True, nullable=False, default="in_progress"
    )
    overall_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    asked_question_ids: Mapped[List[int]] = mapped_column(
        JSON, nullable=False, default=list
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    ended_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    student = relationship("Student")
    domain = relationship("Domain", back_populates="sessions")
    answers = relationship(
        "StudentAnswer",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="StudentAnswer.question_order",
    )


class StudentAnswer(Base):
    """Stores a student's response and structured evaluation for one question."""

    __tablename__ = "student_answers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("interview_sessions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    question_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("questions.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    question_order: Mapped[int] = mapped_column(Integer, nullable=False)
    answer_text: Mapped[str] = mapped_column(Text, nullable=False)
    hints_used: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    time_taken_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    correctness: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    completeness: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    strengths: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    weaknesses: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    missing_concepts: Mapped[List[str]] = mapped_column(
        JSON, nullable=False, default=list
    )
    suggested_answer: Mapped[str] = mapped_column(Text, nullable=False, default="")
    evaluation_method: Mapped[str] = mapped_column(
        String(30), nullable=False, default="rule_based"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    session = relationship("InterviewSession", back_populates="answers")
    question = relationship("Question", back_populates="answers")
