<<<<<<< merge/stage-1
# Track2Hire Backend

Unified backend repository combining:

- `verification/` — Phase 1 Express + MongoDB API (`Code_D-B`, port `5000`, base `/api/v1`)
- `interview/` — Phase 2 FastAPI AI Interview Coach (`ai_interview_coach`, port `8000`, base `/api`)

Both services share the same HS256 `JWT_SECRET` issued by `verification/`.

## Environment Setup

1. Copy `.env.example` to `.env` at the repo root (and/or inside `verification/.env` and `interview/.env`):
   ```powershell
   Copy-Item .env.example .env
   ```
2. Set identical `JWT_SECRET` values (minimum 32 characters) for both services.
3. Never commit `.env` files.

## Run Locally

### 1. Verification Service (Phase 1 — port 5000)
```powershell
cd verification
npm install
npm run dev
```
- Health check: `http://localhost:5000/health`
- Swagger docs: `http://localhost:5000/docs`

### 2. Interview Service (Phase 2 — port 8000)
```powershell
cd interview
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- Health check: `http://localhost:8000/health`
- OpenAPI docs: `http://localhost:8000/docs`

### Optional: Run with Docker Compose
```powershell
docker compose up --build
```

## Tests

### Interview Service (pytest)
```powershell
cd interview
pytest tests -v
```
=======
# track2hire-backend
>>>>>>> main
