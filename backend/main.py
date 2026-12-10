from __future__ import annotations

import io
import os
import zipfile
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from agents.pipeline import run_pramaan_pipeline
from config import get_settings, resolve_active_provider
from data.market_engine import SUPPORTED_TICKERS, get_market_bundle_and_evidence
from data.sample_shocks import get_presets_for_ui
from models import AnalyzeRequest, AnalyzeResponse
from portfolio.paper_ledger import PaperLedger
from quant.monte_carlo_risk import compute_monte_carlo_portfolio
from quant.quant_bayes import compute_quant_prior
from models import JudgeVerdict
from security.quorum_graph import now_ist_str

settings = get_settings()
ledger = PaperLedger(settings.db_path)

app = FastAPI(
    title="Pramaan v2 — Institutional Evidence-Locked Indian Equity Research Desk",
    version="2.0.0",
    description="Non-wrapper Bayesian Quant + Quorum Security Firewall + Verification Compiler + 1,000-path Monte Carlo VaR.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins + ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    provider, fast_model, reasoning_model = resolve_active_provider(settings)
    return {
        "status": "ok",
        "service": "pramaan-v2-backend",
        "provider": provider,
        "fast_model": fast_model,
        "reasoning_model": reasoning_model,
        "timestamp_ist": now_ist_str(),
    }


@app.get("/api/presets")
def presets() -> dict:
    return {
        "tickers": SUPPORTED_TICKERS,
        "shock_presets": get_presets_for_ui(),
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    return await run_pramaan_pipeline(req=req, settings=settings, ledger=ledger)


@app.post("/api/shock", response_model=AnalyzeResponse)
async def inject_shock(req: AnalyzeRequest) -> AnalyzeResponse:
    return await run_pramaan_pipeline(req=req, settings=settings, ledger=ledger)


@app.get("/api/portfolio")
def get_portfolio(ticker: str = "HDFCBANK.NS") -> dict:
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
def reset_portfolio() -> dict:
    ledger.reset()
    return {"status": "reset", "virtual_capital_inr": 1_000_000.0}


@app.get("/api/audit-logs")
def audit_logs(limit: int = 12) -> dict:
    return {"logs": ledger.get_recent_logs(limit=limit)}


@app.get("/api/download-source")
def download_source() -> StreamingResponse:
    project_root = Path(__file__).resolve().parent.parent
    skip_dirs = {".venv", "node_modules", "dist", "__pycache__", ".pytest_cache", ".git", "static"}
    skip_exts = {".db", ".zip", ".pyc"}

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(project_root):
            dirnames[:] = [d for d in dirnames if d not in skip_dirs]
            for f in filenames:
                p = Path(dirpath) / f
                if p.suffix in skip_exts or f == ".env":
                    continue
                zf.write(p, Path("pramaan") / p.relative_to(project_root))

    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="pramaan-v2.zip"'},
    )


STATIC_DIR = Path(__file__).resolve().parent / "static"
if STATIC_DIR.exists():
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str) -> FileResponse:
        target = STATIC_DIR / full_path
        if full_path and target.is_file():
            return FileResponse(target)
        return FileResponse(STATIC_DIR / "index.html")
