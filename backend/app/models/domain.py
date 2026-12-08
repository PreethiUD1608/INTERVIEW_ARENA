"""Domain ORM model representing supported technical interview tracks."""

from typing import List

from sqlalchemy import JSON, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Domain(Base):
    """Represents a technical interview domain (e.g., DSA, Databases, Python)."""

    __tablename__ = "domains"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(
        String(80), unique=True, index=True, nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    topics: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)

    questions = relationship(
        "Question", back_populates="domain", cascade="all, delete-orphan"
    )
    sessions = relationship("InterviewSession", back_populates="domain")
