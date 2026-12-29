from fastapi import APIRouter, Depends, HTTPException
from app.auth import assert_session_owner, get_current_user
from app.models.schemas import SessionSummary
from app.services.report_builder import list_sessions, get_session
from typing import List

router = APIRouter()


@router.get("/sessions", response_model=List[SessionSummary])
async def get_sessions(user: dict = Depends(get_current_user)):
    """Return a list of past interview sessions owned by the caller."""
    return list_sessions(user_id=user["id"])


@router.get("/sessions/{session_id}")
async def get_session_detail(
    session_id: str,
    user: dict = Depends(get_current_user),
):
    """Return the full data for a single session owned by the caller."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    assert_session_owner(session, user)
    return session
