# Track2Hire Backend — Merge Notes (`merge/stage-1`)

## What Changed

### Stage 1.0 — Subtree Merge Skeleton
- Imported `Code_D-B` (`main`) into `verification/` using `git subtree add` (history preserved).
- Imported `ai_interview_coach` (`main`) into `interview/` using `git subtree add` (history preserved), then flattened `interview/backend/*` → `interview/`.
- Added root `.gitignore`, `.env.example`, `README.md`, optional `docker-compose.yml`, and `BACKLOG.md`.
- Original repos (`Code_D-B`, `ai_interview_coach`, `ai-interview-prep`) were left untouched.

### Stage 1.1 — Gemini Model Fix & Duplicate Cleanup (`verification/`)
- Added `verification/src/services/ai/getModel.js` exporting `getModel()` and `toAIServiceError()`.
  - Reads `AI_MODEL` and `GEMINI_API_KEY` strictly from env (no hardcoded `gemini-1.5-flash` fallback).
  - Logs full upstream/config error details via Winston and throws clean `AppError('AI service temporarily unavailable', 503)` without leaking Google URLs or model names.
- Updated `chatbotService.js`, `roadmapGeneratorService.js`, `resumeAnalyzerService.js`, `resourceRecommenderService.js`, and `src/config/openai.js` to use `getModel()`.
- Updated `controllers/ai/analyzeResumeController.js` to return HTTP `400` when no resume file or text is provided (instead of silently using fake text).
- Added `400`, `401`, and `503` responses to Swagger docs in `src/routes/ai.routes.js`.
- **Merged duplicate `validateEnv.js`**: folded AI provider startup warnings from unused `src/config/validateEnv.js` into the active `src/utils/validateEnv.js` and removed `src/config/validateEnv.js`. (Similar controller names in `controllers/ai/*`, `controllers/student/*`, and `controllers/hod/*` serve distinct routes/roles and were kept.)
- Updated `verification/.env.example` with `AI_PROVIDER=gemini`, `AI_MODEL=gemini-2.5-flash`, `GEMINI_API_KEY=`.

### Stage 1.2 — JWT Guard & Multi-Tenant Session Isolation (`interview/`)
- Added `PyJWT>=2.8.0` to `interview/requirements.txt`.
- Added `interview/app/auth.py` with `get_current_user` (HS256 using shared `JWT_SECRET`, payload `{ id, role }`), `get_bearer_token`, and `assert_session_owner`.
- Protected all `/api/*` routers in `app/main.py` while keeping `/` and `/health` public.
- Stored `user_id` on every session JSON; scoped `GET /api/sessions` and cross-session improvement trends to the caller; returned `403` when accessing another user's session across `GET /api/sessions/{id}`, `POST /api/next-question`, `POST /api/batch-questions`, `POST /api/feedback`, and `POST /api/report`.
- Updated `app/config.py` so `ALLOWED_ORIGINS` parses both CSV strings and JSON lists from env.
- Added `interview/tests/test_auth.py` and updated `interview/tests/test_pipeline.py` with valid HS256 JWTs.

### Stage 2 — Evidence Contract (`verification/`)
- Audited `incomplete_tasks.md`, `project_overview.md`, and `docs/API.md`; documented classification and deferred out-of-scope items in `BACKLOG.md`.
- Added `GET /api/v1/student/evidence` (`src/controllers/student/getEvidenceController.js`) returning stable JSON with `studentId`, `name`, `targetRole`, `skills[]`, `resume|null`, `github|null`, `leetcode|null`, `employabilityScore`, `progressSummary`, `generatedAt`. Reuses `scoringAlgorithmService`; missing sources return `null` (never 500). Documented in Swagger.

### Stage 3 — P1 → P2 Handoff (`interview/`)
- Added `P1_API_URL` (default `http://localhost:5000/api/v1`) and `httpx>=0.27.0`.
- Added `interview/app/services/p1_client.py` calling `GET {P1_API_URL}/student/evidence` forwarding the caller's Bearer token (5s timeout, graceful degradation to `None`).
- Stored compact `evidence` and `evidence_highlights` in session JSON during `POST /api/analyse`.
- Updated `prompts/generate_questions.txt` and `prompts/generate_batch_questions.txt` to accept `verified_evidence` (observable facts only).
- Updated `ai_provider.py` (`QwenAIProvider` injects `verified_evidence`; `MockAIProvider` generates distinct repo/skill/gap/LeetCode questions) and `ai_service.py`.
- Added additive fields `evidence_used: bool` and `evidence_highlights: List[str]` to `ResumeAnalysisResponse`, `NextQuestionResponse`, and `BatchQuestionResponse`.
- Added `interview/tests/test_evidence_handoff.py` (21/21 pytest tests passing).

## New Environment Variables
- Root / shared: `JWT_SECRET` (must match in both services)
- `verification/`: `AI_PROVIDER`, `AI_MODEL`, `GEMINI_API_KEY`
- `interview/`: `JWT_SECRET`, `P1_API_URL`, `ALLOWED_ORIGINS`

## How to Run
```powershell
# Verification (port 5000)
cd verification && npm install && npm run dev

# Interview (port 8000)
cd interview && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000

# Interview tests
cd interview && pytest tests -v
```

## Known Issues
- Live MongoDB + real `GEMINI_API_KEY` / `QWEN_API_KEY` were not running in this environment, so live end-to-end DB + upstream Gemini HTTP checks could not be executed; unit/route tests verified `503` error handling, evidence builder, JWT isolation, and offline `mock` provider handoff.
