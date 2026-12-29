"""
Stage 3 handoff tests (Gate G3):
- p1_client degrades gracefully when Phase 1 is unreachable
- compact_evidence produces highlights and drops empty signals
- Evidence is injected into LLM prompt context (QwenAIProvider)
- Two students with different evidence receive visibly different mock questions
"""
import asyncio
import json
import os
import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import jwt
import pytest
from fastapi.testclient import TestClient

SECRET = "test-jwt-secret-key-at-least-32-chars-long"
os.environ["JWT_SECRET"] = SECRET
os.environ["AI_PROVIDER"] = "mock"
os.environ["QWEN_API_KEY"] = ""

from app.config import settings
from app.main import app
from app.services.ai_provider import MockAIProvider, QwenAIProvider
from app.services.p1_client import compact_evidence, fetch_student_evidence
from app.services.session_store import save_session


def _token(uid: str) -> str:
    return jwt.encode({"id": uid, "role": "student"}, SECRET, algorithm="HS256")


def test_p1_client_graceful_degradation():
    async def run():
        with patch("app.services.p1_client.httpx.AsyncClient.get", side_effect=RuntimeError("down")):
            result = await fetch_student_evidence("fake-token")
            assert result is None

    asyncio.run(run())


def test_compact_evidence_extracts_highlights_and_handles_empty():
    empty_ev, empty_hl = compact_evidence({"skills": [], "resume": None, "github": None, "leetcode": None})
    assert empty_ev is None
    assert empty_hl == []

    compact, highlights = compact_evidence(
        {
            "targetRole": "Backend Engineer",
            "skills": ["Python", "FastAPI"],
            "github": {"connected": True, "repoCount": 12, "topRepos": ["distributed-cache"], "languages": ["Python"]},
            "leetcode": {"connected": True, "totalSolved": 140},
            "resume": {"summary": "Built APIs", "skills": ["Python"], "gaps": ["Kubernetes"], "fitScore": 84},
        }
    )
    assert compact is not None
    assert "distributed-cache" in compact["github"]["topRepos"]
    assert any("distributed-cache" in h for h in highlights)
    assert any("140" in h for h in highlights)


def test_qwen_prompt_includes_evidence_text():
    captured_messages = []

    async def fake_create(**kwargs):
        captured_messages.extend(kwargs["messages"])
        content = json.dumps(
            {
                "question": "Walk me through your distributed-cache repo.",
                "question_type": "technical",
                "hint": "Focus on eviction policy and concurrency.",
            }
        )
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    async def run():
        provider = QwenAIProvider()
        provider.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=fake_create)))
        ev = {"github": {"topRepos": ["distributed-cache"]}, "skills": ["Go", "Redis"]}
        await provider.generate_next_question(
            job_role="Backend Engineer",
            resume_analysis={},
            previous_questions=[],
            question_number=1,
            delivery_metrics=None,
            preferred_category="technical",
            evidence=ev,
        )

    asyncio.run(run())
    combined = " ".join(m["content"] for m in captured_messages)
    assert "distributed-cache" in combined
    assert "verified_evidence" in combined


def test_two_students_get_visibly_different_evidence_questions():
    client = TestClient(app)
    sid_a = f"g3_a_{uuid.uuid4().hex[:8]}"
    sid_b = f"g3_b_{uuid.uuid4().hex[:8]}"

    try:
        save_session(
            sid_a,
            {
                "session_id": sid_a,
                "user_id": "student_a",
                "job_role": "Full Stack Engineer",
                "status": "active",
                "evidence": {"github": {"topRepos": ["realtime-chat-engine"]}, "skills": ["WebSockets", "Node.js"]},
                "evidence_highlights": ["GitHub: realtime-chat-engine"],
                "questions": [],
                "answers": [],
            },
        )
        save_session(
            sid_b,
            {
                "session_id": sid_b,
                "user_id": "student_b",
                "job_role": "Full Stack Engineer",
                "status": "active",
                "evidence": {"github": {"topRepos": ["ml-fraud-detector"]}, "skills": ["PyTorch", "SQL"]},
                "evidence_highlights": ["GitHub: ml-fraud-detector"],
                "questions": [],
                "answers": [],
            },
        )

        res_a = client.post(
            "/api/next-question",
            json={"session_id": sid_a, "question_number": 1},
            headers={"Authorization": f"Bearer {_token('student_a')}"},
        )
        res_b = client.post(
            "/api/next-question",
            json={"session_id": sid_b, "question_number": 1},
            headers={"Authorization": f"Bearer {_token('student_b')}"},
        )

        assert res_a.status_code == 200
        assert res_b.status_code == 200
        data_a = res_a.json()
        data_b = res_b.json()

        assert data_a["evidence_used"] is True
        assert data_b["evidence_used"] is True
        assert "realtime-chat-engine" in data_a["question"]
        assert "ml-fraud-detector" in data_b["question"]
        assert data_a["question"] != data_b["question"]
        assert data_a["evidence_highlights"] == ["GitHub: realtime-chat-engine"]
        assert data_b["evidence_highlights"] == ["GitHub: ml-fraud-detector"]
    finally:
        for sid in (sid_a, sid_b):
            path = os.path.join(settings.SESSIONS_DIR, f"{sid}.json")
            if os.path.exists(path):
                os.remove(path)
