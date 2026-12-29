import json
import os
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings

# Resolve paths relative to this file
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_BACKEND_DIR = os.path.dirname(_THIS_DIR)
_PROJECT_ROOT = os.path.dirname(_BACKEND_DIR)


class Settings(BaseSettings):
    # Auth (must match verification service JWT_SECRET)
    JWT_SECRET: str = ""

    # Phase 1 Verification API base URL (for student evidence handoff)
    P1_API_URL: str = "http://localhost:5000/api/v1"

    # AI Provider: 'auto', 'qwen', or 'mock'
    # 'auto' selects 'qwen' if QWEN_API_KEY is non-empty, otherwise 'mock'
    AI_PROVIDER: str = "auto"

    # Qwen / DashScope / OpenAI-compatible endpoint
    QWEN_API_KEY: str = ""
    QWEN_BASE_URL: str = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
    QWEN_MODEL_NAME: str = "qwen-2.5-72b-instruct"

    # Legacy / Alternative keys (fallback to Qwen if set)
    GITHUB_TOKEN: str = ""
    GITHUB_MODELS_ENDPOINT: str = "https://models.inference.ai.azure.com"
    GPT4O_MODEL: str = "gpt-4o"
    GPT4O_MINI_MODEL: str = "gpt-4o-mini"

    # CORS (supports comma-separated string or JSON list in env)
    ALLOWED_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://localhost:3001",
        "http://localhost:5174",
    ]

    # Data paths
    SESSIONS_DIR: str = os.path.join(_BACKEND_DIR, "data", "sessions")
    UPLOADS_DIR: str = os.path.join(_BACKEND_DIR, "data", "uploads")

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v):
        if isinstance(v, list):
            return v
        if isinstance(v, str):
            raw = v.strip()
            if not raw:
                return ["http://localhost:3000"]
            if raw.startswith("["):
                try:
                    parsed = json.loads(raw)
                    if isinstance(parsed, list):
                        return [str(o).strip() for o in parsed if str(o).strip()]
                except ValueError:
                    pass
            return [origin.strip() for origin in raw.split(",") if origin.strip()]
        return v

    class Config:
        # Look for .env in project root first, then interview/
        env_file = (
            os.path.join(_PROJECT_ROOT, ".env"),
            os.path.join(_BACKEND_DIR, ".env"),
        )
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
