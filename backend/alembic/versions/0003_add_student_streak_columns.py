"""Add daily streak tracking columns to students table.

Revision ID: 0003_add_student_streak
Revises: 0002_create_core_tables
Create Date: 2026-11-30 22:48:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_add_student_streak"
down_revision: Union[str, Sequence[str], None] = "0002_create_core_tables"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "students",
        sa.Column(
            "current_streak",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    op.add_column(
        "students",
        sa.Column(
            "longest_streak",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    op.add_column(
        "students",
        sa.Column("last_active_date", sa.Date(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("students", "last_active_date")
    op.drop_column("students", "longest_streak")
    op.drop_column("students", "current_streak")
