"""
AI Service orchestration layer.
Delegates to the active AI Provider (QwenAIProvider or MockAIProvider).
Gracefully catches provider errors and falls back to MockAIProvider to ensure
non-fatal resilience.
"""
import logging
from typing import Dict, Any, Optional, List
from app.config import settings
from app.services.session_store import load_session, save_session
from app.services.ai_provider import get_ai_provider, MockAIProvider

logger = logging.getLogger(__name__)


def _build_previous_answers_summary(session: dict) -> str:
    """
    Build a brief summary of previous answers in this session so the AI
    can compare and track improvement within the session.
    """
    answers = session.get("answers", [])
    if not answers:
        return "No previous answers in this session."

    summaries = []
    for i, a in enumerate(answers, 1):
        scores = a.get("scores", {})
        delivery = a.get("delivery_metrics", {})
        summary = (
            f"Q{i}: content_score={scores.get('overall_score', '?')}/100, "
            f"delivery_score={delivery.get('delivery_score', '?')}/100, "
            f"fillers={delivery.get('filler_count', '?')}, "
            f"confidence_ratio={delivery.get('confidence_ratio', '?')}, "
            f"hedging_count={delivery.get('hedging_count', '?')}"
        )
        summaries.append(summary)

    return " | ".join(summaries)


async def analyse_resume(resume_text: str, job_role: str, session_id: str) -> Dict[str, Any]:
    """
    Analyse a resume against a target job role.
    Gracefully falls back to MockAIProvider on any provider failure.
    """
    provider = get_ai_provider()
    try:
        result = await provider.analyse_resume(resume_text, job_role, session_id)
    except Exception as exc:
        logger.warning(f"Primary AI provider failed in analyse_resume: {exc}. Using Mock fallback.")
        result = await MockAIProvider().analyse_resume(resume_text, job_role, session_id)

    # Persist or update session store
    session = load_session(session_id) or {
        "session_id": session_id,
        "job_role": job_role,
        "questions": [],
        "answers": [],
        "status": "active",
    }
    session["resume_analysis"] = result
    session["job_role"] = job_role
    save_session(session_id, session)

    return result


async def generate_next_question(
    session_id: str,
    question_number: int,
    delivery_metrics: Optional[Dict[str, Any]] = None,
    preferred_category: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """
    Generate the next interview question based on session context.
    """
    session = load_session(session_id)
    if not session:
        return None

    job_role = session.get("job_role", "Candidate")
    resume_analysis = session.get("resume_analysis")
    previous_questions = session.get("questions", [])
    evidence = session.get("evidence")
    evidence_highlights = session.get("evidence_highlights") or []

    provider = get_ai_provider()
    try:
        result = await provider.generate_next_question(
            job_role=job_role,
            resume_analysis=resume_analysis,
            previous_questions=previous_questions,
            question_number=question_number,
            delivery_metrics=delivery_metrics,
            preferred_category=preferred_category,
            evidence=evidence,
        )
    except Exception as exc:
        logger.warning(f"Primary AI provider failed in generate_next_question: {exc}. Using Mock fallback.")
        result = await MockAIProvider().generate_next_question(
            job_role=job_role,
            resume_analysis=resume_analysis,
            previous_questions=previous_questions,
            question_number=question_number,
            delivery_metrics=delivery_metrics,
            preferred_category=preferred_category,
            evidence=evidence,
        )

    result["session_id"] = session_id
    result["question_number"] = question_number
    result["evidence_used"] = bool(evidence)
    result["evidence_highlights"] = evidence_highlights

    # Append question to session
    session.setdefault("questions", []).append(result.get("question"))
    save_session(session_id, session)

    return result


async def generate_batch_questions(
    session_id: str,
    category: Optional[str] = None,
    count: int = 5,
) -> Optional[Dict[str, Any]]:
    """
    Generate a batch of interview questions for a specific category or mixed track.
    """
    session = load_session(session_id)
    if not session:
        return None

    job_role = session.get("job_role", "Candidate")
    resume_analysis = session.get("resume_analysis")
    evidence = session.get("evidence")
    evidence_highlights = session.get("evidence_highlights") or []

    provider = get_ai_provider()
    try:
        result = await provider.generate_batch_questions(
            job_role=job_role,
            resume_analysis=resume_analysis,
            category=category,
            count=count,
            evidence=evidence,
        )
    except Exception as exc:
        logger.warning(f"Primary AI provider failed in generate_batch_questions: {exc}. Using Mock fallback.")
        result = await MockAIProvider().generate_batch_questions(
            job_role=job_role,
            resume_analysis=resume_analysis,
            category=category,
            count=count,
            evidence=evidence,
        )

    result["session_id"] = session_id
    result["category"] = category
    result["evidence_used"] = bool(evidence)
    result["evidence_highlights"] = evidence_highlights

    # Append all generated questions to the session
    questions_list = result.get("questions", [])
    for q in questions_list:
        session.setdefault("questions", []).append(q.get("question"))
    save_session(session_id, session)

    return result


async def score_answer_with_ai(
    session_id: str,
    question: str,
    answer: str,
    delivery_data: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Score a candidate's answer holistically — content AND delivery together.
    """
    session = load_session(session_id)
    job_role = session.get("job_role", "Unknown") if session else "Unknown"
    previous_summary = _build_previous_answers_summary(session) if session else "No previous answers."

    provider = get_ai_provider()
    try:
        return await provider.score_answer(
            job_role=job_role,
            question=question,
            answer=answer,
            delivery_data=delivery_data,
            previous_summary=previous_summary,
        )
    except Exception as exc:
        logger.warning(f"Primary AI provider failed in score_answer: {exc}. Using Mock fallback.")
        return await MockAIProvider().score_answer(
            job_role=job_role,
            question=question,
            answer=answer,
            delivery_data=delivery_data,
            previous_summary=previous_summary,
        )


async def generate_session_report(session_id: str) -> Dict[str, Any]:
    """
    Generate final narrative summary for the session.
    """
    session = load_session(session_id)
    if not session:
        return {}

    provider = get_ai_provider()
    try:
        return await provider.generate_session_report(session)
    except Exception as exc:
        logger.warning(f"Primary AI provider failed in generate_session_report: {exc}. Using Mock fallback.")
        return await MockAIProvider().generate_session_report(session)
