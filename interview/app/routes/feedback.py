from fastapi import APIRouter, Depends
from app.auth import assert_session_owner, get_current_user
from app.models.schemas import FeedbackRequest, FeedbackResponse
from app.services.content_analyser import analyse_content
from app.services.delivery_analyser import analyse_delivery
from app.services.improvement_tracker import compute_improvement_trends
from app.services.session_store import load_session

router = APIRouter()


@router.post("/feedback", response_model=FeedbackResponse)
async def get_feedback(
    payload: FeedbackRequest,
    user: dict = Depends(get_current_user),
):
    """
    Score a single answer holistically — content AND delivery together.
    Verifies session ownership when the session already exists.
    """
    existing = load_session(payload.session_id)
    if existing:
        assert_session_owner(existing, user)

    # Step 1: Deep delivery analysis (algorithmic — fast, deterministic)
    delivery = analyse_delivery(payload.transcript, payload.duration_seconds)

    # Step 2: AI content scoring WITH delivery data for holistic feedback
    content = await analyse_content(
        session_id=payload.session_id,
        question=payload.question,
        answer=payload.transcript,
        delivery_data=delivery,
    )

    # Step 3: Compute improvement trends (scoped to caller's sessions)
    trends = compute_improvement_trends(payload.session_id, user_id=user["id"])

    return FeedbackResponse(
        session_id=payload.session_id,
        question_number=payload.question_number,
        content_score=content,
        delivery_score=delivery,
        improvement_trends=trends,
    )
