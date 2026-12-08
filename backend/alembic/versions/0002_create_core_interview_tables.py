"""Create core interview, question, and analytics tables.

Revision ID: 0002_create_core_tables
Revises: 0001_create_students
Create Date: 2026-11-30 20:10:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_create_core_tables"
down_revision: Union[str, Sequence[str], None] = "0001_create_students"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "domains",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("topics", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_index(op.f("ix_domains_id"), "domains", ["id"], unique=False)
    op.create_index(op.f("ix_domains_slug"), "domains", ["slug"], unique=True)

    op.create_table(
        "questions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("domain_id", sa.Integer(), nullable=False),
        sa.Column("topic", sa.String(length=120), nullable=False),
        sa.Column("difficulty", sa.String(length=30), nullable=False),
        sa.Column("question_text", sa.Text(), nullable=False),
        sa.Column("expected_keywords", sa.JSON(), nullable=False),
        sa.Column("expected_components", sa.JSON(), nullable=False),
        sa.Column("hints", sa.JSON(), nullable=False),
        sa.Column("sample_answer", sa.Text(), nullable=False),
        sa.Column("source", sa.String(length=20), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_questions_difficulty"), "questions", ["difficulty"], unique=False
    )
    op.create_index(
        op.f("ix_questions_domain_id"), "questions", ["domain_id"], unique=False
    )
    op.create_index(op.f("ix_questions_id"), "questions", ["id"], unique=False)
    op.create_index(op.f("ix_questions_topic"), "questions", ["topic"], unique=False)

    op.create_table(
        "interview_sessions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("domain_id", sa.Integer(), nullable=False),
        sa.Column("topic", sa.String(length=120), nullable=False),
        sa.Column("difficulty", sa.String(length=30), nullable=False),
        sa.Column("current_difficulty", sa.String(length=30), nullable=False),
        sa.Column("mode", sa.String(length=30), nullable=False),
        sa.Column("total_questions", sa.Integer(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("overall_score", sa.Float(), nullable=True),
        sa.Column("asked_question_ids", sa.JSON(), nullable=False),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_interview_sessions_domain_id"),
        "interview_sessions",
        ["domain_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_interview_sessions_id"), "interview_sessions", ["id"], unique=False
    )
    op.create_index(
        op.f("ix_interview_sessions_status"),
        "interview_sessions",
        ["status"],
        unique=False,
    )
    op.create_index(
        op.f("ix_interview_sessions_student_id"),
        "interview_sessions",
        ["student_id"],
        unique=False,
    )

    op.create_table(
        "student_answers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("session_id", sa.Integer(), nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("question_order", sa.Integer(), nullable=False),
        sa.Column("answer_text", sa.Text(), nullable=False),
        sa.Column("hints_used", sa.Integer(), nullable=False),
        sa.Column("time_taken_seconds", sa.Integer(), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("correctness", sa.Float(), nullable=False),
        sa.Column("completeness", sa.Float(), nullable=False),
        sa.Column("strengths", sa.JSON(), nullable=False),
        sa.Column("weaknesses", sa.JSON(), nullable=False),
        sa.Column("missing_concepts", sa.JSON(), nullable=False),
        sa.Column("suggested_answer", sa.Text(), nullable=False),
        sa.Column("evaluation_method", sa.String(length=30), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["session_id"], ["interview_sessions.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_student_answers_id"), "student_answers", ["id"], unique=False
    )
    op.create_index(
        op.f("ix_student_answers_question_id"),
        "student_answers",
        ["question_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_student_answers_session_id"),
        "student_answers",
        ["session_id"],
        unique=False,
    )

    op.create_table(
        "performance",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("domain_id", sa.Integer(), nullable=False),
        sa.Column("topic", sa.String(length=120), nullable=False),
        sa.Column("attempts_count", sa.Integer(), nullable=False),
        sa.Column("average_score", sa.Float(), nullable=False),
        sa.Column("is_weak_topic", sa.Boolean(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_performance_domain_id"), "performance", ["domain_id"], unique=False
    )
    op.create_index(op.f("ix_performance_id"), "performance", ["id"], unique=False)
    op.create_index(
        op.f("ix_performance_student_id"), "performance", ["student_id"], unique=False
    )
    op.create_index(
        op.f("ix_performance_topic"), "performance", ["topic"], unique=False
    )

    op.create_table(
        "learning_recommendations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("domain_id", sa.Integer(), nullable=False),
        sa.Column("weak_topic", sa.String(length=120), nullable=False),
        sa.Column("recommended_topics", sa.JSON(), nullable=False),
        sa.Column("recommended_difficulty", sa.String(length=30), nullable=False),
        sa.Column("action_plan", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_learning_recommendations_domain_id"),
        "learning_recommendations",
        ["domain_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_learning_recommendations_id"),
        "learning_recommendations",
        ["id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_learning_recommendations_student_id"),
        "learning_recommendations",
        ["student_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_learning_recommendations_student_id"),
        table_name="learning_recommendations",
    )
    op.drop_index(
        op.f("ix_learning_recommendations_id"), table_name="learning_recommendations"
    )
    op.drop_index(
        op.f("ix_learning_recommendations_domain_id"),
        table_name="learning_recommendations",
    )
    op.drop_table("learning_recommendations")

    op.drop_index(op.f("ix_performance_topic"), table_name="performance")
    op.drop_index(op.f("ix_performance_student_id"), table_name="performance")
    op.drop_index(op.f("ix_performance_id"), table_name="performance")
    op.drop_index(op.f("ix_performance_domain_id"), table_name="performance")
    op.drop_table("performance")

    op.drop_index(op.f("ix_student_answers_session_id"), table_name="student_answers")
    op.drop_index(op.f("ix_student_answers_question_id"), table_name="student_answers")
    op.drop_index(op.f("ix_student_answers_id"), table_name="student_answers")
    op.drop_table("student_answers")

    op.drop_index(
        op.f("ix_interview_sessions_student_id"), table_name="interview_sessions"
    )
    op.drop_index(
        op.f("ix_interview_sessions_status"), table_name="interview_sessions"
    )
    op.drop_index(op.f("ix_interview_sessions_id"), table_name="interview_sessions")
    op.drop_index(
        op.f("ix_interview_sessions_domain_id"), table_name="interview_sessions"
    )
    op.drop_table("interview_sessions")

    op.drop_index(op.f("ix_questions_topic"), table_name="questions")
    op.drop_index(op.f("ix_questions_id"), table_name="questions")
    op.drop_index(op.f("ix_questions_domain_id"), table_name="questions")
    op.drop_index(op.f("ix_questions_difficulty"), table_name="questions")
    op.drop_table("questions")

    op.drop_index(op.f("ix_domains_slug"), table_name="domains")
    op.drop_index(op.f("ix_domains_id"), table_name="domains")
    op.drop_table("domains")
