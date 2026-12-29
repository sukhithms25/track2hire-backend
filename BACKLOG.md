# Track2Hire Backlog & Deferred Items

## Stage 2 Audit — Phase 1 (`verification/`) Gap Classification

Reviewed `verification/incomplete_tasks.md`, `verification/project_overview.md`, and `verification/docs/API.md`.

### Fixed (Blocked Handoff / Security / Contract)
- **Gemini model hardcoding** (`gemini-1.5-flash` fallback in 4 AI services + `src/config/openai.js`) → replaced with shared `src/services/ai/getModel.js` reading `AI_MODEL` strictly from env and mapping failures to clean HTTP `503`.
- **Duplicate `validateEnv.js`** (`src/config/validateEnv.js` vs `src/utils/validateEnv.js`) → merged AI provider startup warnings into `src/utils/validateEnv.js` and removed unused `src/config/validateEnv.js`.
- **Bad input fallback in `POST /api/v1/ai/analyze-resume`** → now returns HTTP `400` instead of silently analyzing placeholder text.
- **Missing P1→P2 evidence contract** → added `GET /api/v1/student/evidence` with Swagger documentation.
- **Missing JWT auth / tenant isolation in `interview/`** → added `app/auth.py` HS256 guard and `user_id` session scoping.

### Backlog (Does Not Block Stage 1–3 Handoff)
- `src/config/github.js` & `src/config/youtube.js` — client helper stubs (GitHub OAuth currently works inline in controller).
- `src/controllers/integrations/youtubeController.js` — YouTube resource search controller (`YOUTUBE_API_KEY` not wired yet).
- `src/services/integrations/linkedInService.js` — LinkedIn OAuth/profile sync.
- `src/services/file/s3Service.js` — cloud storage for resumes (currently local `uploads/`).
- `src/services/notifications/reminderService.js` — expanded automated reminders.
- `src/templates/emails/*.html` — HTML email templates polish.
- `src/validators/schemas/evaluationSchema.js` — HOD manual evaluation schema.
- `src/scripts/migrateData.js` — DB migration runner.
- Empty unit/integration test files in `verification/tests/` (`ai.test.js`, `resumeAnalyzerService.test.js`, `authMiddleware.test.js`, `validationMiddleware.test.js`).
- Pre-existing ESLint warnings/errors in legacy `Code_D-F` dashboard pages (e.g. `@typescript-eslint/no-explicit-any`).
- Note on `incomplete_tasks.md`: several items listed as stubs (e.g. `scoringAlgorithmService.js`, `constants.js`, frontend app) were already implemented before this merge.
- Note on similar controller filenames in `verification/src/controllers/`: `ai/analyzeResumeController.js` (`POST /ai/analyze-resume`) vs `student/analyzeResumeController.js` (`GET /student/resume/analyze`), `ai/generateRoadmapController.js` (`POST /ai/generate-roadmap`) vs `student/generateRoadmapController.js` (`POST /student/roadmap/generate`), and `hod/announcementController.js` vs `student/announcementController.js` serve distinct routes/roles and are intentionally kept separate.

## Out of Scope (Prompt 2 / Future Phases)
- Contradiction detector (resume/GitHub claims vs interview answers)
- Recruiter verdict & recruiter dashboard
- Future AGI tracing / observability
- Whisper speech-to-text backend
- ElevenLabs voice synthesis
- MediaPipe video/posture analysis
- Vector database / RAG memory
- Salary negotiation round
- MySQL migration (not used; MongoDB + JSON session store only)
