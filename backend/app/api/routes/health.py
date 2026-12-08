"""Health check endpoint verifying API availability and PostgreSQL status."""

from fastapi import APIRouter

from app.core.config import get_settings
from app.db.session import check_database_connection

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check() -> dict:
    """Return service health, environment info, and database connectivity status."""
    settings = get_settings()
    db_ok, db_detail = check_database_connection()
    return {
        "status": "ok" if db_ok else "degraded",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "database": {
            "connected": db_ok,
            "detail": db_detail if db_ok else "PostgreSQL connection unavailable",
        },
    }
