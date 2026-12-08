"""Phase 3 tests for password hashing, JWT tokens, validation, and auth routes."""

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.deps import get_current_student
from app.api.routes.auth import login_student, register_student
from app.api.routes.students import get_student_profile
from app.core.security import (
    InvalidTokenError,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.db.base import Base
from app.main import app
from app.schemas.student import StudentLoginRequest, StudentRegisterRequest


@pytest.fixture()
def db_session() -> Session:
    """Provide an isolated in-memory SQLAlchemy session for auth route unit tests."""
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_auth_routes_registered_in_openapi() -> None:
    paths = set(app.openapi()["paths"].keys())
    assert "/api/auth/register" in paths
    assert "/api/auth/login" in paths
    assert "/api/students/profile" in paths


def test_password_hashing_and_verification() -> None:
    hashed = hash_password("SecurePass123")
    assert hashed != "SecurePass123"
    assert verify_password("SecurePass123", hashed) is True
    assert verify_password("WrongPass123", hashed) is False


def test_jwt_create_and_decode() -> None:
    token = create_access_token(subject=42, extra_claims={"usn": "1TE25CS209"})
    payload = decode_access_token(token)
    assert payload["sub"] == "42"
    assert payload["usn"] == "1TE25CS209"

    with pytest.raises(InvalidTokenError):
        decode_access_token("not.a.valid.token")


def test_student_registration_validation() -> None:
    with pytest.raises(ValidationError):
        StudentRegisterRequest(
            name="Preethi U D",
            email="invalid-email",
            usn="1TE25CS209",
            roll_number="28",
            password="Password1",
        )

    with pytest.raises(ValidationError):
        StudentRegisterRequest(
            name="Preethi U D",
            email="preethi@example.com",
            usn="1TE25CS209",
            roll_number="28",
            password="onlyletters",
        )


def test_register_login_and_profile_flow(db_session: Session) -> None:
    register_payload = StudentRegisterRequest(
        name="  Preethi U D ",
        email="Preethi@Example.com",
        usn="1te25cs209",
        roll_number="28",
        password="Password123",
    )
    reg_res = register_student(register_payload, db=db_session)
    assert reg_res.token_type == "bearer"
    assert reg_res.student.email == "preethi@example.com"
    assert reg_res.student.usn == "1TE25CS209"
    assert reg_res.student.roll_number == "28"

    # Duplicate email should raise 409 Conflict
    with pytest.raises(HTTPException) as dup_exc:
        register_student(register_payload, db=db_session)
    assert dup_exc.value.status_code == 409

    # Login with valid credentials
    login_res = login_student(
        StudentLoginRequest(email="preethi@example.com", password="Password123"),
        db=db_session,
    )
    assert login_res.access_token

    # Login with wrong password should raise 401
    with pytest.raises(HTTPException) as bad_login:
        login_student(
            StudentLoginRequest(email="preethi@example.com", password="WrongPassword1"),
            db=db_session,
        )
    assert bad_login.value.status_code == 401

    # Protected dependency & profile endpoint
    creds = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials=login_res.access_token
    )
    current = get_current_student(credentials=creds, db=db_session)
    profile = get_student_profile(db=db_session, current_student=current)
    assert profile.email == "preethi@example.com"
    assert profile.usn == "1TE25CS209"
    assert profile.current_streak == 1

    # Missing credentials should raise 401
    with pytest.raises(HTTPException) as missing_auth:
        get_current_student(credentials=None, db=db_session)
    assert missing_auth.value.status_code == 401
