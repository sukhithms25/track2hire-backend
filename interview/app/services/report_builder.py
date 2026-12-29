import json
import os
from datetime import datetime
from app.config import settings
from app.services.ai_service import generate_session_report
from app.services.session_store import load_session, save_session, list_all_sessions
from app.services.improvement_tracker import (
    compute_improvement_trends,
    compute_within_session_trends,
)


async def build_report(session_id: str) -> dict | None:
    """
    Assemble the final interview report:
    1. Load the session data.
    2. Compute aggregate scores from individual answers.
    3. Compute within-session delivery trends (warmup, per-question).
    4. Compute cross-session improvement trends.
    5. Call AI for an overall narrative summary.
    6. Persist the final report and return it.
    """
    session = load_session(session_id)
    if not session:
        session = {
            "session_id": session_id,
            "job_role": "Candidate",
            "created_at": datetime.utcnow().isoformat(),
            "status": "active",
            "questions": [],
            "answers": [],
        }

    answers = session.get("answers", [])
    content_scores = []
    delivery_scores = []

    for a in answers:
        scores = a.get("scores", {})
        delivery = a.get("delivery_metrics", {})

        if "overall_score" in scores:
            content_scores.append(scores["overall_score"])
        if "delivery_score" in delivery:
            delivery_scores.append(delivery["delivery_score"])

    avg_content = round(sum(content_scores) / len(content_scores), 1) if content_scores else 0.0
    avg_delivery = round(sum(delivery_scores) / len(delivery_scores), 1) if delivery_scores else 0.0
    overall = round((avg_content + avg_delivery) / 2, 1) if (content_scores or delivery_scores) else 0.0

    # Compute within-session trends (warmup, per-question improvement)
    within_trends = compute_within_session_trends(session_id) if answers else {}
    session["within_session_trends"] = within_trends

    # Compute cross-session improvement trends (scoped to owner)
    owner_id = session.get("user_id")
    improvement_trends = compute_improvement_trends(session_id, user_id=owner_id) if answers else None
    if improvement_trends:
        session["cross_session_trends"] = improvement_trends

    # AI narrative summary (uses enriched session data)
    ai_summary = await generate_session_report(session_id)
    if not ai_summary:
        ai_summary = {
            "ai_summary": {
                "executive_summary": "Session completed. Practice more questions to build in-depth performance trends.",
                "key_strengths": ["Completed initial practice flow", "Engagement with interview environment"],
                "primary_growth_areas": ["Answer additional questions for deep skill metrics"],
                "readiness_verdict": "Practice in Progress",
            }
        }

    report = {
        "session_id": session_id,
        "job_role": session.get("job_role", "Candidate"),
        "completed_at": datetime.utcnow().isoformat(),
        "total_questions": len(answers),
        "average_content_score": avg_content,
        "average_delivery_score": avg_delivery,
        "overall_score": overall,
        "ai_summary": ai_summary.get("ai_summary", ai_summary),
        "answers": answers,
        "improvement_trends": improvement_trends,
        "ai_provider": ai_summary.get("ai_provider", "mock"),
    }

    # Persist report into session
    session["report"] = report
    session["status"] = "completed"
    save_session(session_id, session)

    return report


def list_sessions(user_id: str | None = None) -> list:
    """Return summary info for sessions (scoped to user_id when provided)."""
    sessions = list_all_sessions()
    summaries = []
    for s in sessions:
        if user_id is not None and str(s.get("user_id", "")) != str(user_id):
            continue
        summaries.append({
            "session_id": s.get("session_id"),
            "job_role": s.get("job_role"),
            "status": s.get("status", "active"),
            "overall_score": s.get("report", {}).get("overall_score"),
            "completed_at": s.get("report", {}).get("completed_at"),
            "total_questions": len(s.get("answers", [])) or len(s.get("questions", [])),
        })

    return summaries


def get_session(session_id: str) -> dict | None:
    """Return a single session by ID."""
    return load_session(session_id)
