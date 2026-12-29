from fastapi import APIRouter, Depends, HTTPException
from app.auth import assert_session_owner, get_current_user
from app.models.schemas import ReportRequest, ReportResponse
from app.services.report_builder import build_report
from app.services.session_store import load_session

router = APIRouter()


@router.post("/report", response_model=ReportResponse)
async def generate_report(
    payload: ReportRequest,
    user: dict = Depends(get_current_user),
):
    """
    Assemble the final interview report for a completed session.
    Reads persisted Q&A data and generates an AI summary.
    """
    session = load_session(payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    assert_session_owner(session, user)

    report = await build_report(payload.session_id)
    if not report:
        raise HTTPException(status_code=404, detail="Session not found or incomplete.")
    return report
