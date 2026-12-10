from __future__ import annotations

import io
import os
import uuid
import zipfile
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from agents.pipeline import run_pramaan_pipeline
from config import get_settings, resolve_active_provider
from data.market_engine import SUPPORTED_TICKERS, get_market_bundle_and_evidence
from data.sample_shocks import get_presets_for_ui
from models import AnalyzeRequest, AnalyzeResponse, JudgeVerdict
from portfolio.paper_ledger import PaperLedger
from session_state import SessionLedgerStore, validate_session_id
from quant.monte_carlo_risk import compute_monte_carlo_portfolio
from quant.quant_bayes import compute_quant_prior
from security.quorum_graph import now_ist_str

settings = get_settings()
app = FastAPI(
    title="Pramaan — Evidence Research Workbench",
    version="2.1.0",
    description=(
        "An inspectable Indian-equity research workflow combining source screening, "
        "event corroboration, claim verification, deterministic quantitative analysis, "
        "and an educational paper portfolio. Not investment advice."
    ),
)

# The production app is served from one origin. CORS is only enabled for explicit local/dev origins.
if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin for origin in settings.cors_origins if origin != "*"],
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "X-Pramaan-Session"],
    )

_LEDGER_STORE = SessionLedgerStore(settings.db_path.parent / ".sessions", max_sessions=200)


@app.middleware("http")
async def browser_session_middleware(request: Request, call_next):
    """Give each browser a random, opaque demo session; this is not user authentication."""
    supplied_header = request.headers.get("x-pramaan-session")
    supplied_cookie = request.cookies.get("pramaan_session")
    session_id = validate_session_id(supplied_header) or validate_session_id(supplied_cookie)
    created = session_id is None
    request.state.pramaan_session_id = session_id or str(uuid.uuid4())
    response = await call_next(request)
    if created:
        response.set_cookie(
            "pramaan_session",
            request.state.pramaan_session_id,
            max_age=60 * 60 * 24 * 30,
            httponly=True,
            secure=request.url.scheme == "https",
            samesite="lax",
            path="/",
        )
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    return response


def _ledger_for(request: Request) -> PaperLedger:
    return _LEDGER_STORE.get(getattr(request.state, "pramaan_session_id", None))


@app.get("/health")
def health() -> dict:
    provider, fast_model, reasoning_model = resolve_active_provider(settings)
    return {
        "status": "ok",
        "service": "pramaan",
        "version": app.version,
        "provider": provider,
        "fast_model": fast_model,
        "reasoning_model": reasoning_model,
        "portfolio_storage": "ephemeral_browser_session_sqlite",
        "timestamp_ist": now_ist_str(),
    }


@app.get("/api/presets")
def presets() -> dict:
    return {"tickers": SUPPORTED_TICKERS, "shock_presets": get_presets_for_ui()}


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest, request: Request) -> AnalyzeResponse:
    return await run_pramaan_pipeline(req=req, settings=settings, ledger=_ledger_for(request))


@app.post("/api/shock", response_model=AnalyzeResponse)
async def inject_shock(req: AnalyzeRequest, request: Request) -> AnalyzeResponse:
    return await run_pramaan_pipeline(req=req, settings=settings, ledger=_ledger_for(request))


@app.get("/api/portfolio")
def get_portfolio(request: Request, ticker: str = "HDFCBANK.NS") -> dict:
    ledger = _ledger_for(request)
    bundle, _ = get_market_bundle_and_evidence(ticker, ttl_seconds=settings.market_cache_ttl_seconds)
    q_prior = compute_quant_prior(bundle)
    dummy_verdict = JudgeVerdict(
        direction="NEUTRAL_RANGE",
        probability_pct=int(round(q_prior.quant_prior_prob_pct)),
        confidence_low=max(15, int(round(q_prior.quant_prior_prob_pct)) - 7),
        confidence_high=min(85, int(round(q_prior.quant_prior_prob_pct)) + 7),
        horizon_weeks=4,
        synthesis="Portfolio state query.",
        quant_prior=q_prior,
    )
    v_cap, cash_inr, positions = ledger.load_state(active_snapshot=bundle.snapshot)
    summary = compute_monte_carlo_portfolio(v_cap, cash_inr, positions, bundle, dummy_verdict)
    return summary.model_dump()


@app.post("/api/portfolio/reset")
def reset_portfolio(request: Request) -> dict:
    _ledger_for(request).reset()
    return {"status": "reset", "virtual_capital_inr": 1_000_000.0}


@app.get("/api/audit-logs")
def audit_logs(request: Request, limit: int = 12) -> dict:
    safe_limit = max(1, min(int(limit), 100))
    return {"logs": _ledger_for(request).get_recent_logs(limit=safe_limit)}


@app.get("/api/download-source")
def download_source() -> StreamingResponse:
    project_root = Path(__file__).resolve().parent.parent
    skip_dirs = {".venv", "node_modules", "dist", "__pycache__", ".pytest_cache", ".git", "static", ".sessions"}
    skip_exts = {".db", ".zip", ".pyc"}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(project_root):
            dirnames[:] = [d for d in dirnames if d not in skip_dirs]
            for filename in filenames:
                path = Path(dirpath) / filename
                if path.suffix in skip_exts or filename in {".env", ".DS_Store"}:
                    continue
                zf.write(path, Path("pramaan") / path.relative_to(project_root))
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="pramaan-source.zip"'},
    )


STATIC_DIR = Path(__file__).resolve().parent / "static"
if STATIC_DIR.exists():
    if (STATIC_DIR / "assets").exists():
        app.mount("/assets", StaticFiles(directory=str(STATIC_DIR / "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str) -> FileResponse:
        target = (STATIC_DIR / full_path).resolve()
        if full_path and target.is_file() and STATIC_DIR.resolve() in target.parents:
            return FileResponse(target)
        return FileResponse(STATIC_DIR / "index.html")
