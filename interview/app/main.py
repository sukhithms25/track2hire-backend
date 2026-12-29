from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.auth import get_current_user
from app.routes import resume, interview, feedback, report, sessions
from app.config import settings

app = FastAPI(
    title="AI Interview Coach API",
    description="Backend API for AI-powered interview coaching",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Protected API routers (require valid HS256 JWT from Phase 1)
_auth_deps = [Depends(get_current_user)]
app.include_router(resume.router, prefix="/api", tags=["Resume"], dependencies=_auth_deps)
app.include_router(interview.router, prefix="/api", tags=["Interview"], dependencies=_auth_deps)
app.include_router(feedback.router, prefix="/api", tags=["Feedback"], dependencies=_auth_deps)
app.include_router(report.router, prefix="/api", tags=["Report"], dependencies=_auth_deps)
app.include_router(sessions.router, prefix="/api", tags=["Sessions"], dependencies=_auth_deps)


@app.get("/")
async def root():
    return {"message": "AI Interview Coach API is running 🚀"}


@app.get("/health")
async def health():
    return {"status": "ok"}
