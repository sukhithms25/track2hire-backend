"""
AI Provider Abstraction Layer for AI Interview Coach.
Implements:
- BaseAIProvider (Protocol/Interface)
- QwenAIProvider (Production LLM via OpenAI-compatible endpoint)
- MockAIProvider (Deterministic, offline development fallback)
"""
import abc
import json
import logging
import os
import re
from typing import Dict, Any, Optional, List
from openai import AsyncOpenAI
from app.config import settings
from app.services.fallback_questions import get_fallback_questions_for_role

logger = logging.getLogger(__name__)


def _load_prompt(name: str) -> str:
    """Load prompt template from prompts directory."""
    prompt_path = os.path.join(
        os.path.dirname(__file__), "..", "prompts", f"{name}.txt"
    )
    if os.path.exists(prompt_path):
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""


class BaseAIProvider(abc.ABC):
    @abc.abstractmethod
    async def analyse_resume(self, resume_text: str, job_role: str, session_id: str) -> Dict[str, Any]:
        pass

    @abc.abstractmethod
    async def generate_batch_questions(
        self,
        job_role: str,
        resume_analysis: Optional[Dict[str, Any]],
        category: Optional[str],
        count: int,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        pass

    @abc.abstractmethod
    async def generate_next_question(
        self,
        job_role: str,
        resume_analysis: Optional[Dict[str, Any]],
        previous_questions: List[str],
        question_number: int,
        delivery_metrics: Optional[Dict[str, Any]],
        preferred_category: Optional[str],
        evidence: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        pass

    @abc.abstractmethod
    async def score_answer(
        self,
        job_role: str,
        question: str,
        answer: str,
        delivery_data: Optional[Dict[str, Any]],
        previous_summary: str,
    ) -> Dict[str, Any]:
        pass

    @abc.abstractmethod
    async def generate_session_report(self, session_data: Dict[str, Any]) -> Dict[str, Any]:
        pass


class QwenAIProvider(BaseAIProvider):
    """
    Qwen LLM Provider using the standard OpenAI-compatible SDK.
    Configured via settings.QWEN_BASE_URL and settings.QWEN_API_KEY.
    """

    def __init__(self):
        api_key = settings.QWEN_API_KEY or settings.GITHUB_TOKEN
        base_url = settings.QWEN_BASE_URL
        if not settings.QWEN_API_KEY and settings.GITHUB_TOKEN:
            base_url = settings.GITHUB_MODELS_ENDPOINT
        self.model = settings.QWEN_MODEL_NAME if settings.QWEN_API_KEY else settings.GPT4O_MODEL
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)

    async def analyse_resume(self, resume_text: str, job_role: str, session_id: str) -> Dict[str, Any]:
        system_prompt = _load_prompt("analyse_resume")
        user_message = f"Job Role: {job_role}\n\nResume:\n{resume_text}"
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
        data = json.loads(response.choices[0].message.content)
        data["ai_provider"] = "qwen"
        data["session_id"] = session_id
        data["job_role"] = job_role
        return data

    async def generate_batch_questions(
        self,
        job_role: str,
        resume_analysis: Optional[Dict[str, Any]],
        category: Optional[str],
        count: int,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        system_prompt = _load_prompt("generate_batch_questions")
        context = {
            "job_role": job_role,
            "resume_analysis": resume_analysis or {},
            "category": category,
            "count": count,
            "verified_evidence": evidence,
        }
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(context)},
            ],
            response_format={"type": "json_object"},
            temperature=0.7,
        )
        data = json.loads(response.choices[0].message.content)
        data["ai_provider"] = "qwen"
        return data

    async def generate_next_question(
        self,
        job_role: str,
        resume_analysis: Optional[Dict[str, Any]],
        previous_questions: List[str],
        question_number: int,
        delivery_metrics: Optional[Dict[str, Any]],
        preferred_category: Optional[str],
        evidence: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        system_prompt = _load_prompt("generate_questions")
        context = {
            "job_role": job_role,
            "resume_analysis": resume_analysis,
            "previous_questions": previous_questions,
            "question_number": question_number,
            "last_delivery_metrics": delivery_metrics,
            "preferred_category": preferred_category,
            "verified_evidence": evidence,
        }
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(context)},
            ],
            response_format={"type": "json_object"},
            temperature=0.7,
        )
        data = json.loads(response.choices[0].message.content)
        data["ai_provider"] = "qwen"
        data["question_number"] = question_number
        return data

    async def score_answer(
        self,
        job_role: str,
        question: str,
        answer: str,
        delivery_data: Optional[Dict[str, Any]],
        previous_summary: str,
    ) -> Dict[str, Any]:
        system_prompt = _load_prompt("score_answer")
        payload = {
            "job_role": job_role,
            "question": question,
            "answer": answer,
            "delivery_data": delivery_data,
            "previous_answers_summary": previous_summary,
        }
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(payload)},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        data = json.loads(response.choices[0].message.content)
        data["ai_provider"] = "qwen"
        return data

    async def generate_session_report(self, session_data: Dict[str, Any]) -> Dict[str, Any]:
        system_prompt = _load_prompt("session_report")
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(session_data)},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
        data = json.loads(response.choices[0].message.content)
        data["ai_provider"] = "qwen"
        return data


class MockAIProvider(BaseAIProvider):
    """
    Deterministic Mock AI Provider.
    Generates rich, realistic interview analysis, questions, and feedback
    without external network calls.
    """

    async def analyse_resume(self, resume_text: str, job_role: str, session_id: str) -> Dict[str, Any]:
        text_lower = resume_text.lower()
        core_skills = [
            "python", "javascript", "typescript", "react", "fastapi", "sql",
            "docker", "kubernetes", "aws", "git", "rest api", "system design",
            "ci/cd", "agile", "communication", "leadership", "problem solving"
        ]
        found = [s for s in core_skills if s in text_lower]
        if not found:
            found = ["Problem Solving", "Technical Communication", "Project Execution", "Team Collaboration"]

        score = min(92.0, max(65.0, 50.0 + len(found) * 4.0))

        return {
            "session_id": session_id,
            "job_role": job_role,
            "skills_found": found,
            "experience_summary": f"Demonstrated background with practical exposure to {', '.join(found[:4])} tailored for {job_role}.",
            "strengths": [
                f"Solid foundation in {found[0] if found else 'core methodologies'}",
                "Clear project delivery track record",
                "Direct alignment with technical competencies for this role",
            ],
            "gaps": [
                "Quantified production business metrics and impact percentages",
                "Deeper architectural trade-off documentation",
            ],
            "overall_fit_score": round(score, 1),
            "suggested_focus_areas": [
                "System architecture under high concurrency",
                "Resolving cross-functional stakeholder disagreements",
                "Production incident triage and mitigation",
            ],
            "ai_provider": "mock",
        }

    def _build_evidence_questions(
        self, job_role: str, evidence: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        if not evidence or not isinstance(evidence, dict):
            return []

        items: List[Dict[str, Any]] = []
        gh = evidence.get("github") or {}
        top_repos = gh.get("topRepos") or []
        if top_repos:
            repo = top_repos[0]
            items.append({
                "question": f"You list {repo} on GitHub — walk me through its architecture, one hard trade-off you made, and how you tested it for a {job_role} role.",
                "question_type": "technical",
                "hint": f"Reference specific components, data flow, and measurable results from {repo}.",
                "difficulty": "medium",
            })

        skills = evidence.get("skills") or []
        if skills:
            skill_pair = ", ".join(skills[:2])
            items.append({
                "question": f"Your verified profile highlights {skill_pair}. Tell me about a concrete feature or bug where you applied {skills[0]} end to end.",
                "question_type": "technical",
                "hint": "Explain the problem, design choices, and observable outcome.",
                "difficulty": "easy",
            })

        resume_ev = evidence.get("resume") or {}
        gaps = resume_ev.get("gaps") or []
        if gaps:
            items.append({
                "question": f"Your resume analysis flagged {gaps[0]} as a growth area for {job_role}. How would you ramp up on {gaps[0]} in your first 30 days?",
                "question_type": "situational",
                "hint": "Outline a concrete learning and validation plan tied to a real deliverable.",
                "difficulty": "medium",
            })

        lc = evidence.get("leetcode") or {}
        if lc.get("totalSolved"):
            items.append({
                "question": f"With {lc['totalSolved']} LeetCode problems solved, walk me through your systematic approach when facing an unfamiliar algorithmic problem under time constraints.",
                "question_type": "technical",
                "hint": "Cover clarifying constraints, brute-force baseline, optimization, and edge cases.",
                "difficulty": "hard",
            })

        return items

    async def generate_batch_questions(
        self,
        job_role: str,
        resume_analysis: Optional[Dict[str, Any]],
        category: Optional[str],
        count: int,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        ev_questions = self._build_evidence_questions(job_role, evidence)
        if category:
            ev_questions = [q for q in ev_questions if q["question_type"] == category]
        fallback = get_fallback_questions_for_role(job_role, category=category, count=count)
        merged = (ev_questions + fallback)[:count]
        return {
            "category": category,
            "questions": merged,
            "ai_provider": "mock",
        }

    async def generate_next_question(
        self,
        job_role: str,
        resume_analysis: Optional[Dict[str, Any]],
        previous_questions: List[str],
        question_number: int,
        delivery_metrics: Optional[Dict[str, Any]],
        preferred_category: Optional[str],
        evidence: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        ev_questions = self._build_evidence_questions(job_role, evidence)
        if preferred_category:
            matching_ev = [q for q in ev_questions if q["question_type"] == preferred_category]
            if matching_ev:
                ev_questions = matching_ev

        pool = ev_questions + get_fallback_questions_for_role(
            job_role, category=preferred_category, count=10
        )
        # pick a question not already in previous_questions
        selected = None
        for item in pool:
            if item["question"] not in previous_questions:
                selected = item
                break
        if not selected:
            selected = pool[(question_number - 1) % len(pool)]

        return {
            "question_number": question_number,
            "question": selected["question"],
            "question_type": selected.get("question_type", "technical"),
            "hint": selected.get("hint", "Focus on clear structure and quantifiable results."),
            "ai_provider": "mock",
        }

    async def score_answer(
        self,
        job_role: str,
        question: str,
        answer: str,
        delivery_data: Optional[Dict[str, Any]],
        previous_summary: str,
    ) -> Dict[str, Any]:
        words = answer.strip().split()
        word_count = len(words)
        
        # Algorithmic score weighting
        relevance = 85.0 if word_count >= 40 else max(50.0, word_count * 2.0)
        depth = min(90.0, max(50.0, word_count * 1.1))
        clarity = 82.0
        confidence = 80.0
        star = 78.0 if any(k in answer.lower() for k in ["situation", "task", "action", "result", "when", "i led", "we achieved"]) else 65.0
        overall = round((relevance * 0.3 + depth * 0.25 + clarity * 0.15 + confidence * 0.15 + star * 0.15), 1)

        quotes = []
        if word_count > 10:
            first_clause = " ".join(words[:min(6, len(words))])
            quotes.append({
                "quote": first_clause,
                "type": "strength",
                "issue": "Clear framing of the situation.",
                "suggestion": "Good introductory hook. Keep maintaining direct eye-contact/cadence.",
            })
        if delivery_data and delivery_data.get("filler_count", 0) > 2:
            fillers = list(delivery_data.get("filler_words_found", {}).keys())
            quotes.append({
                "quote": fillers[0] if fillers else "um",
                "type": "filler",
                "issue": f"Spotted filler word usage ({fillers[0] if fillers else 'um'}).",
                "suggestion": "Pause silently instead of using vocalized fillers when collecting your thoughts.",
            })

        return {
            "overall_score": overall,
            "relevance_score": relevance,
            "depth_score": depth,
            "star_score": star,
            "clarity_score": clarity,
            "confidence_score": confidence,
            "feedback": (
                f"You provided a structured response that addressed the prompt. "
                f"Your explanation demonstrated familiarity with the expectations of a {job_role}. "
                f"To elevate this answer further, anchor your outcomes to measurable KPIs and business impact."
            ),
            "critical_mistakes": [] if word_count >= 30 else ["Answer was relatively brief; consider detailing the specific actions you took."],
            "moment_annotations": quotes,
            "suggestions": [
                "Structure your narrative firmly around Action taken vs Measurable Result achieved.",
                "Mention the tools or architectural patterns specifically to demonstrate mastery.",
            ],
            "ai_provider": "mock",
        }

    async def generate_session_report(self, session_data: Dict[str, Any]) -> Dict[str, Any]:
        job_role = session_data.get("job_role", "Candidate")
        answers = session_data.get("answers", [])
        total_answers = len(answers)
        avg_score = session_data.get("overall_score", 78.0)

        return {
            "ai_summary": {
                "executive_summary": (
                    f"Candidate completed {total_answers} practice interview questions for the {job_role} position. "
                    f"Demonstrated solid conceptual competence, sound situational reasoning, and clear communication."
                ),
                "key_strengths": [
                    "Strong problem-solving decomposition",
                    "Clear, professional speaking tone and pace",
                    "Good alignment with the core responsibilities of the role",
                ],
                "primary_growth_areas": [
                    "Incorporate more quantifiable metrics into project outcomes",
                    "Reduce filler words when transitioning between thoughts",
                ],
                "readiness_verdict": "Interview Ready with Minor Polish" if avg_score >= 75 else "Developing - Practice Recommended",
            },
            "ai_provider": "mock",
        }


def get_ai_provider() -> BaseAIProvider:
    """
    Factory to return the active AI provider based on configuration.
    Non-fatal fallback: if Qwen is selected but fails initialization or has no key,
    returns MockAIProvider.
    """
    mode = (settings.AI_PROVIDER or "auto").lower()

    if mode == "qwen":
        if settings.QWEN_API_KEY or settings.GITHUB_TOKEN:
            try:
                return QwenAIProvider()
            except Exception as e:
                logger.warning(f"Failed to initialize QwenAIProvider: {e}. Falling back to MockAIProvider.")
                return MockAIProvider()
        logger.info("AI_PROVIDER is 'qwen' but no API key configured. Falling back to MockAIProvider.")
        return MockAIProvider()

    elif mode == "auto":
        if settings.QWEN_API_KEY or settings.GITHUB_TOKEN:
            try:
                return QwenAIProvider()
            except Exception as e:
                logger.warning(f"Failed to initialize Qwen in auto mode: {e}. Falling back to MockAIProvider.")
                return MockAIProvider()
        return MockAIProvider()

    else:
        return MockAIProvider()
