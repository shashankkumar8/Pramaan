from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    gemini_api_key: str
    gemini_fast_model: str
    gemini_reasoning_model: str
    groq_api_key: str
    groq_model: str
    openai_api_key: str
    openai_model: str
    openai_base_url: str
    db_path: Path
    cors_origins: list[str]
    market_cache_ttl_seconds: int


def get_settings() -> Settings:
    db_raw = os.getenv("PRAMAAN_DB_PATH", "pramaan.db")
    db_path = Path(db_raw)
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path

    cors_raw = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
    )
    cors_origins = [o.strip() for o in cors_raw.split(",") if o.strip()]

    return Settings(
        llm_provider=os.getenv("LLM_PROVIDER", "auto").strip().lower(),
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_fast_model=os.getenv("GEMINI_FAST_MODEL", "gemini-2.5-flash-lite").strip(),
        gemini_reasoning_model=os.getenv("GEMINI_REASONING_MODEL", "gemini-2.5-flash").strip(),
        groq_api_key=os.getenv("GROQ_API_KEY", "").strip(),
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip(),
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "").strip(),
        db_path=db_path,
        cors_origins=cors_origins,
        market_cache_ttl_seconds=int(os.getenv("MARKET_CACHE_TTL_SECONDS", "300")),
    )


def resolve_active_provider(settings: Settings) -> tuple[str, str, str]:
    """Return (provider_name, fast_model, reasoning_model)."""
    pref = settings.llm_provider
    if pref == "gemini" or (pref == "auto" and settings.gemini_api_key):
        if settings.gemini_api_key:
            return ("gemini", settings.gemini_fast_model, settings.gemini_reasoning_model)
    if pref == "groq" or (pref == "auto" and settings.groq_api_key):
        if settings.groq_api_key:
            return ("groq", settings.groq_model, settings.groq_model)
    if pref == "openai" or (pref == "auto" and settings.openai_api_key):
        if settings.openai_api_key:
            return ("openai", settings.openai_model, settings.openai_model)
    return (
        "deterministic-local",
        "pramaan-q-extractor-v1",
        "pramaan-debate-engine-v1",
    )


# Approximate blended cost per 1M tokens in INR (for telemetry transparency)
MODEL_COST_INR_PER_1M_TOKENS = {
    "gemini-2.5-flash-lite": 12.0,
    "gemini-2.5-flash": 38.0,
    "llama-3.3-70b-versatile": 50.0,
    "gpt-4o-mini": 30.0,
    "pramaan-q-extractor-v1": 0.0,
    "pramaan-debate-engine-v1": 0.0,
}


def estimate_cost_inr(tokens: int, model_name: str) -> float:
    rate = MODEL_COST_INR_PER_1M_TOKENS.get(model_name, 25.0)
    return round((tokens / 1_000_000) * rate, 4)
