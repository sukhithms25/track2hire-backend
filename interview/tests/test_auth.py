"""
Authentication & multi-tenant session isolation tests for interview/.
"""
import os
import uuid
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

SECRET = "test-jwt-secret-key-at-least-32-chars-long"
os.environ["JWT_SECRET"] = SECRET
os.environ["AI_PROVIDER"] = "mock"
os.environ["QWEN_API_KEY"] = ""

from app.config import settings
from app.main import app


def _make_token(user_id: str, role: str = "student", expired: bool = False) -> str:
    payload = {"id": user_id, "role": role}
    if expired:
        payload["exp"] = datetime.now(timezone.utc) - timedelta(minutes=5)
    return jwt.encode(payload, SECRET, algorithm="HS256")


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def session_cleanup():
    created = []
    yield created
    for sid in created:
        path = os.path.join(settings.SESSIONS_DIR, f"{sid}.json")
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass


def test_public_endpoints_without_token(client):
    assert client.get("/health").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/").status_code == 200


@pytest.mark.parametrize(
    "method,path,kwargs",
    [
        ("GET", "/api/sessions", {}),
        ("GET", "/api/sessions/some-id", {}),
        ("POST", "/api/next-question", {"json": {"session_id": "s1", "question_number": 1}}),
        ("POST", "/api/batch-questions", {"json": {"session_id": "s1", "count": 2}}),
        (
            "POST",
            "/api/feedback",
            {
                "json": {
                    "session_id": "s1",
                    "question_number": 1,
                    "question": "Q",
                    "transcript": "Answer text",
                }
            },
        ),
        ("POST", "/api/report", {"json": {"session_id": "s1"}}),
    ],
)
def test_protected_routes_require_token(client, method, path, kwargs):
    res = client.request(method, path, **kwargs)
    assert res.status_code == 401


def test_invalid_and_expired_tokens_return_401(client):
    bad = {"Authorization": "Bearer not-a-jwt"}
    assert client.get("/api/sessions", headers=bad).status_code == 401

    expired = {"Authorization": f"Bearer {_make_token('u1', expired=True)}"}
    assert client.get("/api/sessions", headers=expired).status_code == 401

    missing_id = jwt.encode({"sub": "u1", "role": "student"}, SECRET, algorithm="HS256")
    assert (
        client.get("/api/sessions", headers={"Authorization": f"Bearer {missing_id}"}).status_code
        == 401
    )


def test_valid_token_and_session_isolation(client, session_cleanup):
    sid = f"auth_iso_{uuid.uuid4().hex[:8]}"
    session_cleanup.append(sid)

    user_a = {"Authorization": f"Bearer {_make_token('user_a')}"}
    user_b = {"Authorization": f"Bearer {_make_token('user_b')}"}

    # User A creates a session via batch-questions
    r1 = client.post(
        "/api/batch-questions",
        json={"session_id": sid, "category": "technical", "count": 2},
        headers=user_a,
    )
    assert r1.status_code == 200

    # User A sees own session
    list_a = client.get("/api/sessions", headers=user_a)
    assert list_a.status_code == 200
    assert any(s["session_id"] == sid for s in list_a.json())

    # User A can fetch detail
    assert client.get(f"/api/sessions/{sid}", headers=user_a).status_code == 200

    # User B does NOT see User A's session in list
    list_b = client.get("/api/sessions", headers=user_b)
    assert list_b.status_code == 200
    assert not any(s["session_id"] == sid for s in list_b.json())

    # User B gets 403 on all operations against User A's session
    assert client.get(f"/api/sessions/{sid}", headers=user_b).status_code == 403
    assert (
        client.post(
            "/api/next-question",
            json={"session_id": sid, "question_number": 2},
            headers=user_b,
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/batch-questions",
            json={"session_id": sid, "count": 2},
            headers=user_b,
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/feedback",
            json={
                "session_id": sid,
                "question_number": 1,
                "question": "Q",
                "transcript": "My answer",
            },
            headers=user_b,
        ).status_code
        == 403
    )
    assert (
        client.post("/api/report", json={"session_id": sid}, headers=user_b).status_code == 403
    )


def test_allowed_origins_parses_csv():
    from app.config import Settings

    s = Settings(ALLOWED_ORIGINS="http://localhost:3000, https://app.example.com")
    assert s.ALLOWED_ORIGINS == ["http://localhost:3000", "https://app.example.com"]
