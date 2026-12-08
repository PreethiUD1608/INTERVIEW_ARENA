"""Pydantic schemas package."""

from app.schemas.domain import DomainResponse, QuestionPublicResponse
from app.schemas.interview import (
    AnswerEvaluationResponse,
    EndInterviewResponse,
    InterviewHistoryItem,
    InterviewSessionResponse,
    InterviewStartRequest,
    InterviewStartResponse,
    NextQuestionResponse,
    SubmitAnswerRequest,
)
from app.schemas.performance import (
    DashboardResponse,
    DomainPerformanceItem,
    PerformanceReportResponse,
    RecommendedTopicItem,
    ReportQuestionItem,
)
from app.schemas.student import (
    StudentLoginRequest,
    StudentRegisterRequest,
    StudentResponse,
    TokenResponse,
)

__all__ = [
    "AnswerEvaluationResponse",
    "DashboardResponse",
    "DomainPerformanceItem",
    "DomainResponse",
    "EndInterviewResponse",
    "InterviewHistoryItem",
    "InterviewSessionResponse",
    "InterviewStartRequest",
    "InterviewStartResponse",
    "NextQuestionResponse",
    "PerformanceReportResponse",
    "QuestionPublicResponse",
    "RecommendedTopicItem",
    "ReportQuestionItem",
    "StudentLoginRequest",
    "StudentRegisterRequest",
    "StudentResponse",
    "SubmitAnswerRequest",
    "TokenResponse",
]
