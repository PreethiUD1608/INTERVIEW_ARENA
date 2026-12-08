"""Pydantic schemas for configuring, running, evaluating, and listing interviews."""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.domain import QuestionPublicResponse


class InterviewStartRequest(BaseModel):
    """Configuration submitted by the student before starting a mock interview."""

    domain_id: int = Field(..., gt=0)
    topic: str = Field(default="All Topics", min_length=1, max_length=120)
    difficulty: Literal["Beginner", "Intermediate", "Advanced"] = "Beginner"
    total_questions: int = Field(default=5, ge=1, le=15)
    duration_minutes: int = Field(default=15, ge=5, le=60)
    mode: Literal["Practice", "Timed", "Adaptive"] = "Practice"


class InterviewSessionResponse(BaseModel):
    """Serialized state of an interview session."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    domain_id: int
    domain_name: str
    topic: str
    difficulty: str
    current_difficulty: str
    mode: str
    total_questions: int
    duration_minutes: int
    status: str
    overall_score: Optional[float] = None
    started_at: datetime
    ended_at: Optional[datetime] = None


class SubmitAnswerRequest(BaseModel):
    """Payload submitted by the student for evaluating one question."""

    question_id: int = Field(..., gt=0)
    answer_text: str = Field(default="", max_length=12000)
    hints_used: int = Field(default=0, ge=0, le=5)
    time_taken_seconds: int = Field(default=0, ge=0)
    evaluation_mode: Literal["auto", "rule_based", "ai"] = "auto"
    programming_language: Optional[str] = Field(default=None, max_length=30)


class AnswerEvaluationResponse(BaseModel):
    """Structured evaluation feedback returned for a submitted answer."""

    answer_id: int
    question_id: int
    score: float
    correctness: float
    completeness: float
    strengths: List[str]
    weaknesses: List[str]
    missing_concepts: List[str]
    suggested_answer: str
    evaluation_method: str
    has_more_questions: bool
    adaptive_preview: Optional[str] = None


class InterviewStartResponse(BaseModel):
    """Response returned when starting or restoring an interview session."""

    session: InterviewSessionResponse
    current_question: QuestionPublicResponse
    question_number: int = 1
    answered_question_ids: List[int] = Field(default_factory=list)
    latest_evaluation: Optional[AnswerEvaluationResponse] = None


class NextQuestionResponse(BaseModel):
    """Response returned when advancing to the next interview question."""

    session: InterviewSessionResponse
    current_question: QuestionPublicResponse
    question_number: int
    adaptation_note: str


class EndInterviewResponse(BaseModel):
    """Summary returned when finalizing an interview session."""

    session_id: int
    status: str
    overall_score: float
    answered_count: int


class InterviewHistoryItem(BaseModel):
    """Compact summary row for dashboard recent attempts and history table."""

    id: int
    domain_id: int
    domain_name: str
    topic: str
    difficulty: str
    mode: str
    total_questions: int
    answered_count: int
    status: str
    overall_score: Optional[float] = None
    started_at: datetime
    ended_at: Optional[datetime] = None
