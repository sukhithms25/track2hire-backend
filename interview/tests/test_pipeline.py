"""
Comprehensive verification test suite for AI Interview Coach backend.
Tests:
1. Fallback question generation
2. MockAIProvider analysis, batch questions, next question, answer scoring, and report
3. Resume parsing validation
4. Session-first persistence invariant
5. Non-fatal AI degradation
"""
import unittest
import asyncio
import os
import shutil
from datetime import datetime

# Configure environment for testing
os.environ["AI_PROVIDER"] = "mock"
os.environ["QWEN_API_KEY"] = ""
os.environ["JWT_SECRET"] = "test-jwt-secret-key-at-least-32-chars-long"

from app.config import settings
from app.services.fallback_questions import get_fallback_questions_for_role
from app.services.ai_provider import MockAIProvider, get_ai_provider
from app.services.session_store import save_session, load_session, list_all_sessions
from app.services.resume_parser import parse_resume
from app.services.delivery_analyser import analyse_delivery
from app.services.content_analyser import analyse_content
from app.services.report_builder import build_report


class TestBackendPipeline(unittest.TestCase):
    def setUp(self):
        self.session_id = f"test_session_{int(datetime.utcnow().timestamp())}"
        self.job_role = "Senior Software Engineer"

    def tearDown(self):
        session_file = os.path.join(settings.SESSIONS_DIR, f"{self.session_id}.json")
        if os.path.exists(session_file):
            try:
                os.remove(session_file)
            except OSError:
                pass

    def test_fallback_questions(self):
        # 1. Specific category
        hr_questions = get_fallback_questions_for_role(self.job_role, category="hr", count=5)
        self.assertEqual(len(hr_questions), 5)
        for q in hr_questions:
            self.assertEqual(q["question_type"], "hr")
            self.assertIn("question", q)
            self.assertIn("hint", q)

        # 2. Mixed categories
        mixed = get_fallback_questions_for_role(self.job_role, category=None, count=5)
        self.assertEqual(len(mixed), 5)
        types = {q["question_type"] for q in mixed}
        self.assertGreater(len(types), 1, "Should generate a mix of categories when category is None")

    def test_mock_ai_provider(self):
        async def run():
            provider = MockAIProvider()
            
            # 1. Resume analysis
            resume_sample = "Experienced Python and React developer. Skilled in FastAPI, SQL, Docker, and AWS."
            res = await provider.analyse_resume(resume_sample, self.job_role, self.session_id)
            self.assertEqual(res["session_id"], self.session_id)
            self.assertEqual(res["ai_provider"], "mock")
            self.assertGreater(res["overall_fit_score"], 0)
            self.assertTrue(len(res["skills_found"]) > 0)

            # 2. Batch questions
            batch = await provider.generate_batch_questions(self.job_role, res, "technical", 5)
            self.assertEqual(len(batch["questions"]), 5)
            self.assertEqual(batch["ai_provider"], "mock")

            # 3. Next question
            next_q = await provider.generate_next_question(
                job_role=self.job_role,
                resume_analysis=res,
                previous_questions=[],
                question_number=1,
                delivery_metrics=None,
                preferred_category="technical",
            )
            self.assertIn("question", next_q)
            self.assertEqual(next_q["ai_provider"], "mock")

            # 4. Score answer
            sample_answer = "In my last project, I led the redesign of our payment microservice using FastAPI and PostgreSQL, which reduced latency by 35%."
            score = await provider.score_answer(
                job_role=self.job_role,
                question="Tell me about a complex project.",
                answer=sample_answer,
                delivery_data={"filler_count": 0, "delivery_score": 85},
                previous_summary="No previous answers.",
            )
            self.assertIn("overall_score", score)
            self.assertGreater(score["overall_score"], 60)
            self.assertEqual(score["ai_provider"], "mock")

            # 5. Report
            session_data = {
                "session_id": self.session_id,
                "job_role": self.job_role,
                "answers": [{"question": "Q1", "answer": sample_answer, "scores": score, "delivery_metrics": {"delivery_score": 85}}],
                "overall_score": 80.0,
            }
            rep = await provider.generate_session_report(session_data)
            self.assertIn("ai_summary", rep)
            self.assertEqual(rep["ai_provider"], "mock")

        asyncio.run(run())

    def test_session_lifecycle_and_report_builder(self):
        async def run():
            # Session-First: Save session
            init_session = {
                "session_id": self.session_id,
                "job_role": self.job_role,
                "status": "active",
                "questions": ["Q1"],
                "answers": [],
            }
            save_session(self.session_id, init_session)

            loaded = load_session(self.session_id)
            self.assertIsNotNone(loaded)
            self.assertEqual(loaded["session_id"], self.session_id)

            # Build report for empty/fresh session without crashing
            rep = await build_report(self.session_id)
            self.assertIsNotNone(rep)
            self.assertEqual(rep["session_id"], self.session_id)
            self.assertEqual(rep["total_questions"], 0)

        asyncio.run(run())

    def test_delivery_analyser_algorithmic(self):
        sample_transcript = "Um, like, I built a reliable system, you know, and basically improved throughput."
        res = analyse_delivery(sample_transcript, duration_seconds=15)
        self.assertIn("filler_count", res)
        self.assertGreater(res["filler_count"], 0)
        self.assertIn("wpm", res)
        self.assertIn("delivery_score", res)


class TestFastAPIRoutes(unittest.TestCase):
    def setUp(self):
        import jwt
        from fastapi.testclient import TestClient
        from app.main import app
        self.client = TestClient(app)
        self.session_id = f"test_api_{int(datetime.now().timestamp())}"
        token = jwt.encode(
            {"id": "student_test_1", "role": "student"},
            os.environ["JWT_SECRET"],
            algorithm="HS256",
        )
        self.headers = {"Authorization": f"Bearer {token}"}

    def tearDown(self):
        session_file = os.path.join(settings.SESSIONS_DIR, f"{self.session_id}.json")
        if os.path.exists(session_file):
            try:
                os.remove(session_file)
            except OSError:
                pass

    def test_health_check(self):
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {"status": "ok"})

    def test_reject_doc_extension(self):
        # Must reject .doc format
        files = {"file": ("resume.doc", b"dummy content", "application/msword")}
        data = {"job_role": "Backend Engineer"}
        res = self.client.post("/api/analyse", files=files, data=data, headers=self.headers)
        self.assertEqual(res.status_code, 400)
        self.assertIn("Only PDF (.pdf) and Word (.docx)", res.json()["detail"])

    def test_end_to_end_api_flow(self):
        # 1. Batch questions
        batch_res = self.client.post(
            "/api/batch-questions",
            json={"session_id": self.session_id, "category": "technical", "count": 5},
            headers=self.headers,
        )
        self.assertEqual(batch_res.status_code, 200)
        data = batch_res.json()
        self.assertEqual(len(data["questions"]), 5)
        self.assertEqual(data["ai_provider"], "mock")

        # 2. Next question
        next_res = self.client.post(
            "/api/next-question",
            json={"session_id": self.session_id, "question_number": 2, "preferred_category": "hr"},
            headers=self.headers,
        )
        self.assertEqual(next_res.status_code, 200)
        self.assertIn("question", next_res.json())

        # 3. Submit feedback
        feed_res = self.client.post(
            "/api/feedback",
            json={
                "session_id": self.session_id,
                "question_number": 1,
                "question": "Tell me about yourself.",
                "transcript": "I am a backend engineer who worked with Python and Docker for 3 years.",
                "duration_seconds": 20.0
            },
            headers=self.headers,
        )
        self.assertEqual(feed_res.status_code, 200)
        feed_data = feed_res.json()
        self.assertIn("content_score", feed_data)
        self.assertIn("delivery_score", feed_data)

        # 4. Final report
        rep_res = self.client.post(
            "/api/report",
            json={"session_id": self.session_id},
            headers=self.headers,
        )
        self.assertEqual(rep_res.status_code, 200)
        rep_data = rep_res.json()
        self.assertEqual(rep_data["session_id"], self.session_id)
        self.assertIn("ai_summary", rep_data)

        # 5. List sessions
        sess_res = self.client.get("/api/sessions", headers=self.headers)
        self.assertEqual(sess_res.status_code, 200)
        self.assertIsInstance(sess_res.json(), list)


if __name__ == "__main__":
    unittest.main()
