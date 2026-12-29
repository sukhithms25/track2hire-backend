from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from app.auth import get_bearer_token, get_current_user
from app.services.p1_client import compact_evidence, fetch_student_evidence
from app.services.resume_parser import parse_resume
from app.services.ai_service import analyse_resume
from app.services.ai_provider import MockAIProvider
from app.services.session_store import save_session
from app.models.schemas import ResumeAnalysisResponse
from datetime import datetime
import uuid, os, shutil, logging
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/analyse", response_model=ResumeAnalysisResponse)
async def analyse_resume_endpoint(
    file: UploadFile = File(...),
    job_role: str = Form(...),
    user: dict = Depends(get_current_user),
    bearer_token: str = Depends(get_bearer_token),
):
    """
    Upload a resume (PDF or DOCX) and receive a structured analysis
    along with a new session_id to carry through the interview.
    Session is minted and persisted BEFORE AI analysis.
    """
    filename_lower = (file.filename or "").lower()
    if not (filename_lower.endswith(".pdf") or filename_lower.endswith(".docx")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF (.pdf) and Word (.docx) files are supported.",
        )

    session_id = str(uuid.uuid4())
    os.makedirs(settings.UPLOADS_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename)[1].lower()
    temp_path = os.path.join(settings.UPLOADS_DIR, f"{session_id}{ext}")

    # 1. First write and parse resume
    try:
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        resume_text = parse_resume(temp_path)
    except Exception as e:
        logger.error(f"Error parsing resume {file.filename}: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to extract text from resume: {str(e)}")
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

    # 2. Fetch Phase 1 student evidence (non-fatal: degrades to None on failure)
    raw_evidence = await fetch_student_evidence(bearer_token)
    compact_ev, evidence_highlights = compact_evidence(raw_evidence)

    # 3. SESSION-FIRST INVARIANT: Session is created & persisted BEFORE AI analysis
    initial_session = {
        "session_id": session_id,
        "user_id": user["id"],
        "job_role": job_role,
        "filename": file.filename,
        "created_at": datetime.utcnow().isoformat(),
        "status": "active",
        "resume_preview": resume_text[:400],
        "evidence": compact_ev,
        "evidence_highlights": evidence_highlights,
        "questions": [],
        "answers": [],
    }
    save_session(session_id, initial_session)

    # 4. Attempt AI analysis with non-fatal fallback
    try:
        analysis = await analyse_resume(resume_text, job_role, session_id)
    except Exception as e:
        logger.warning(f"Analysis failed for session {session_id}: {e}. Employing MockAIProvider fallback.")
        analysis = await MockAIProvider().analyse_resume(resume_text, job_role, session_id)

    # Guarantee session_id and additive evidence metadata are stamped
    analysis["session_id"] = session_id
    analysis["job_role"] = job_role
    analysis["evidence_used"] = bool(compact_ev)
    analysis["evidence_highlights"] = evidence_highlights

    return analysis
