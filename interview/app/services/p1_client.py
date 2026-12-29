"""
Client for fetching verified Phase 1 student evidence from verification/.
Always degrades gracefully (returns None) on any timeout or upstream error.
"""
import logging
import os
from typing import Any, Dict, List, Optional, Tuple

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


def _get_p1_api_url() -> str:
    return (os.environ.get("P1_API_URL") or settings.P1_API_URL or "").rstrip("/")


async def fetch_student_evidence(bearer_token: str) -> Optional[Dict[str, Any]]:
    base_url = _get_p1_api_url()
    if not base_url or not bearer_token:
        return None

    url = f"{base_url}/student/evidence"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                url,
                headers={"Authorization": f"Bearer {bearer_token}"},
            )
        if resp.status_code != 200:
            logger.warning(f"P1 evidence fetch returned HTTP {resp.status_code}")
            return None
        payload = resp.json()
        if not isinstance(payload, dict):
            return None
        # Unwrap P1 ApiResponse envelope { success, data, message }
        evidence = payload.get("data") if isinstance(payload.get("data"), dict) else payload
        return evidence
    except Exception as exc:
        logger.warning(f"P1 evidence fetch failed (continuing without evidence): {exc}")
        return None


def compact_evidence(
    evidence: Optional[Dict[str, Any]],
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """
    Produces a compact evidence object suitable for storing in session JSON
    and injecting into question-generation prompts, plus human-readable
    highlight chips for the frontend.
    """
    if not evidence or not isinstance(evidence, dict):
        return None, []

    highlights: List[str] = []

    skills = [str(s) for s in (evidence.get("skills") or []) if s][:8]
    resume_raw = evidence.get("resume") if isinstance(evidence.get("resume"), dict) else None
    github_raw = evidence.get("github") if isinstance(evidence.get("github"), dict) else None
    leetcode_raw = evidence.get("leetcode") if isinstance(evidence.get("leetcode"), dict) else None

    compact: Dict[str, Any] = {
        "targetRole": evidence.get("targetRole") or None,
        "skills": skills,
        "employabilityScore": evidence.get("employabilityScore"),
    }

    if github_raw and github_raw.get("connected"):
        top_repos = [str(r) for r in (github_raw.get("topRepos") or []) if r][:5]
        languages = [str(l) for l in (github_raw.get("languages") or []) if l][:5]
        compact["github"] = {
            "username": github_raw.get("username"),
            "repoCount": github_raw.get("repoCount"),
            "topRepos": top_repos,
            "languages": languages,
        }
        if top_repos:
            highlights.append(f"GitHub: {', '.join(top_repos[:2])}")
        elif github_raw.get("repoCount"):
            highlights.append(f"GitHub: {github_raw['repoCount']} repos")

    if leetcode_raw and leetcode_raw.get("connected"):
        total_solved = leetcode_raw.get("totalSolved", 0)
        compact["leetcode"] = {
            "username": leetcode_raw.get("username"),
            "totalSolved": total_solved,
        }
        highlights.append(f"LeetCode: {total_solved} solved")

    if resume_raw:
        resume_skills = [str(s) for s in (resume_raw.get("skills") or []) if s][:8]
        resume_gaps = [str(g) for g in (resume_raw.get("gaps") or []) if g][:5]
        compact["resume"] = {
            "summary": str(resume_raw.get("summary") or "")[:240],
            "skills": resume_skills,
            "gaps": resume_gaps,
            "fitScore": resume_raw.get("fitScore"),
        }
        if resume_gaps:
            highlights.append(f"Focus gap: {resume_gaps[0]}")
        elif resume_raw.get("fitScore") is not None:
            highlights.append(f"Resume fit: {round(float(resume_raw['fitScore']))}%")

    if skills:
        highlights.append(f"Skills: {', '.join(skills[:3])}")

    # Require at least one concrete signal to mark evidence_used=True
    has_signal = bool(
        skills
        or compact.get("github")
        or compact.get("leetcode")
        or compact.get("resume")
    )
    if not has_signal:
        return None, []

    return compact, highlights[:5]
