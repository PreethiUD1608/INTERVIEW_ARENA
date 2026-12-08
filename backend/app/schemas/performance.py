"""Pydantic schemas for student dashboard KPIs, reports, and learning roadmap."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from app.schemas.interview import InterviewHistoryItem, InterviewSessionResponse
from app.schemas.student import StudentResponse


class DomainPerformanceItem(BaseModel):
    """Aggregated score metrics per technical domain."""

    domain_id: int
    domain_name: str
    attempts_count: int
    average_score: float


class RecommendedTopicItem(BaseModel):
    """Recommended topic/focus item displayed on the student dashboard."""

    id: int
    domain_id: int
    domain_name: str
    weak_topic: str
    recommended_topics: List[str]
    recommended_difficulty: str
    action_plan: str


class StreakDayItem(BaseModel):
    """Single day entry in the student's 7-day fire streak strip."""

    date: str
    label: str
    active: bool
    is_today: bool


class DashboardResponse(BaseModel):
    """Complete data payload for the Student Dashboard."""

    student: StudentResponse
    total_interviews_completed: int
    total_questions_answered: int
    average_score: float
    strongest_domain: Optional[str] = None
    weak_topics: List[str] = []
    weekly_streak: List[StreakDayItem] = []
    recent_attempts: List[InterviewHistoryItem]
    domain_performance: List[DomainPerformanceItem]
    recommended_topics: List[RecommendedTopicItem]


class ReportQuestionItem(BaseModel):
    """Per-question evaluation details inside a post-interview report."""

    question_order: int
    question_id: int
    topic: str
    difficulty: str
    question_text: str
    answer_text: str
    hints_used: int
    time_taken_seconds: int
    score: float
    correctness: float
    completeness: float
    strengths: List[str]
    weaknesses: List[str]
    missing_concepts: List[str]
    suggested_answer: str
    evaluation_method: str


class PerformanceReportResponse(BaseModel):
    """Detailed post-interview performance report and next-practice guidance."""

    session: InterviewSessionResponse
    overall_score: float
    average_correctness: float
    average_completeness: float
    answered_count: int
    domain_average_score: float
    strong_topics: List[str]
    weak_topics: List[str]
    improvement_suggestions: List[str]
    recommended_next_session: Dict[str, Any]
    question_results: List[ReportQuestionItem]
