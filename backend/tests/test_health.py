"""Phase 1 smoke tests for FastAPI app, routes, and configuration."""

from app.api.routes.health import health_check
from app.core.config import get_settings
from app.main import app, root


def test_app_routes_registered() -> None:
    paths = set(app.openapi()["paths"].keys())
    assert "/" in paths
    assert "/api/health" in paths


def test_root_endpoint() -> None:
    data = root()
    assert data["message"] == "InterviewArena API is running"
    assert data["docs"] == "/docs"


def test_health_endpoint_when_db_connected(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.api.routes.health.check_database_connection",
        lambda: (True, "connected"),
    )
    data = health_check()
    assert data["status"] == "ok"
    assert data["service"] == "InterviewArena API"
    assert data["database"]["connected"] is True


def test_health_endpoint_when_db_unavailable(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.api.routes.health.check_database_connection",
        lambda: (False, "connection refused"),
    )
    data = health_check()
    assert data["status"] == "degraded"
    assert data["database"]["connected"] is False


def test_settings_cors_parsing() -> None:
    settings = get_settings()
    assert "http://localhost:5173" in settings.cors_origins_list
