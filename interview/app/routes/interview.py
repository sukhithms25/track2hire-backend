from fastapi import APIRouter, Depends
from app.auth import assert_session_owner, get_current_user
from app.models.schemas import (
    NextQuestionRequest, NextQuestionResponse,
    BatchQuestionRequest, BatchQuestionResponse,
)
from app.services.ai_service import generate_next_question, generate_batch_questions
from app.services.delivery_analyser import analyse_delivery
from app.services.session_store import load_session, save_session
from datetime import datetime

router = APIRouter()


def _ensure_session_exists(session_id: str, user: dict, default_role: str = "Candidate"):
    session = load_session(session_id)
    if session:
        assert_session_owner(session, user)
        return session

    session = {
        "session_id": session_id,
        "user_id": user["id"],
        "job_role": default_role,
        "created_at": datetime.utcnow().isoformat(),
        "status": "active",
        "questions": [],
        "answers": [],
    }
    save_session(session_id, session)
    return session


@router.post("/next-question", response_model=NextQuestionResponse)
async def next_question(
    payload: NextQuestionRequest,
    user: dict = Depends(get_current_user),
):
    """
    Given the current session state and (optionally) the candidate's
    last answer transcript, return the next interview question.
    Also runs delivery analysis on the previous answer if provided.
    """
    _ensure_session_exists(payload.session_id, user)

    delivery_metrics = None
    if payload.last_answer_transcript:
        delivery_metrics = analyse_delivery(
            payload.last_answer_transcript,
            payload.duration_seconds,
        )

    question = await generate_next_question(
        session_id=payload.session_id,
        question_number=payload.question_number,
        delivery_metrics=delivery_metrics,
        preferred_category=payload.preferred_category,
    )

    return question


@router.post("/batch-questions", response_model=BatchQuestionResponse)
async def batch_questions(
    payload: BatchQuestionRequest,
    user: dict = Depends(get_current_user),
):
    """
    Generate a batch of interview questions at once for a specific category.
    Used when the user selects a category (HR, Technical, etc.) to populate
    the question bank with 5 questions of that type.
    """
    _ensure_session_exists(payload.session_id, user)

    result = await generate_batch_questions(
        session_id=payload.session_id,
        category=payload.category,
        count=payload.count,
    )

    return result
