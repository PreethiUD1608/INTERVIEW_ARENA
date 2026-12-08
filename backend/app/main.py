"""FastAPI application entrypoint for InterviewArena."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.auth import router as auth_router
from app.api.routes.domains import router as domains_router
from app.api.routes.health import router as health_router
from app.api.routes.interviews import router as interviews_router
from app.api.routes.performance import router as performance_router
from app.api.routes.students import router as students_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="Interactive Mock Interview Simulator REST API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(students_router, prefix="/api")
app.include_router(domains_router, prefix="/api")
app.include_router(interviews_router, prefix="/api")
app.include_router(performance_router, prefix="/api")


@app.get("/")
def root() -> dict:
    """Root endpoint confirming the API server is running."""
    return {"message": "InterviewArena API is running", "docs": "/docs"}
