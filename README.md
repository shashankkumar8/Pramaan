# Pramaan v2 — Institutional-Grade, Non-Wrapper Indian Equity Research Desk

**Pramaan v2** is an autonomous, manipulation-resistant Indian equity research workstation built for the **PromptWaves ("Signal in the Noise")** hackathon.

**Strict Non-Wrapper Invariant:** The LLM never computes financial metrics, never invents probabilities, never sizes trades, and never touches raw untrusted external text inside the Judge or Portfolio layer. Every quantitative forecast, citation tie-out, quorum quarantine decision, and 1,000-path Monte Carlo VaR executes deterministically in Python (`numpy`, `scipy`, `pandas`, `scikit-learn`).

---

## The 5 Non-Wrapper Engines

1. **Empirical Quant Prior & Bayesian Log-Odds Engine (`backend/quant/quant_bayes.py`)**
   - Pulls 2 years of live NSE OHLCV (`stock`, `^NSEI`, and 3 live NSE sector peers via `yfinance`).
   - Computes a 5-factor Quant Composite (20D/60D Relative Alpha, Volatility-Adjusted Trend, RSI-14 Signal, Live Peer Valuation Z-score, Beta Risk) plus a vectorized **1-Year Walk-Forward Brier Score** (benchmarked against `0.250` naive baseline).
   - Updates posterior log-odds via discrete Likelihood Ratio (`LR`) buckets weighted by Source Tier (`Tier 1 = 1.0`, `Tier 2 = 0.65`, `Tier 3 = 0.0`), capped to `[-1.1, +1.1]` qualitative shift and `[15%, 85%]` posterior bounds, rendered as a **Bayesian Waterfall Chart**.

2. **Zero-Trust Security Firewall & Quorum Corroboration Graph (`backend/security/security_engine.py`, `quorum_graph.py`)**
   - Strips zero-width Unicode, Unicode Tag characters, HTML comments, hidden Markdown link titles, and base64 command payloads.
   - Applies per-request 12-hex-char Spotlighting delimiters (`<<<DATA_<nonce>>>>`) + an internal Canary Tripwire (`PRAMAAN_CANARY_7x2k`).
   - Classifies sources (`Tier 1 = 2.0`, `Tier 2 = 1.0`, `Tier 3 = 0.25`) into `(Entity, EventCategory)` triples. High-impact `FRAUD_OR_LEGAL` and `M_AND_A` events require **Quorum >= 2.0**; single-source Tier 3 rumours (`0.25 < 2.0`) lock in Quarantine with `LR = 1.00 (BLOCKED)`.

3. **Verification Compiler & Numeric Tie-Out Engine (`backend/security/verification_compiler.py`)**
   - Indexes every accepted passage with `SHA-256` hashes and exact character offsets `[char_start:char_end]`.
   - Verifies every claim via normalized substring OR `scikit-learn` TF-IDF cosine similarity (`>= 0.72`) AND a `<= 0.5%` numeric tie-out against the cited passage and live exchange metrics.

4. **1,000-Path Correlated Monte Carlo Risk Engine (`backend/quant/monte_carlo_risk.py`)**
   - Simulates 1,000 Cholesky-correlated 20-day portfolio paths using the empirical covariance matrix of active NSE holdings and `^NSEI`, emitting 95% 4-week **VaR**, **CVaR (Expected Shortfall)**, **Sector HHI**, and Volatility-Targeted Fractional Kelly sizing locked inside `15%` single-stock / `30%` sector / `-10%` drawdown / `10%-25%` cash reserve caps, plus 3 deterministic stress scenarios.

5. **SEBI-Compliant Retail & Hindi Audio Layer (`backend/agents/retail_explainer.py`)**
   - Dual-mode **Analyst View** and **First-Time Investor View**, with **English**, **Hindi (Devanagari)**, and **Hinglish** translations, browser Web Speech API (`en-IN`/`hi-IN`) playback, and a deterministic compliance scrubber.

---

## Routes & API Endpoints

- **Frontend Routes:**
  - `/` — Editorial Landing Page & Architecture Overview
  - `/desk` — Live Institutional Research Desk & Judge Shock Control Panel
  - `/privacy` — Privacy Policy
  - `/terms` — Terms & SEBI Regulatory Disclosures
- **Backend Endpoints:**
  - `GET /health`
  - `GET /api/presets`
  - `POST /api/analyze`
  - `POST /api/shock`
  - `GET /api/portfolio`
  - `POST /api/portfolio/reset`
  - `GET /api/audit-logs`

---

## Local Setup & Verification

```bash
# 1. Backend
cd backend
.\.venv\Scripts\Activate.ps1   # or source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 2. Frontend
cd ../frontend
npm install
npm run dev
```

### Automated Tests & Production Build
```bash
# Run Pramaan v2 Market Shocks, Quorum, and Numeric Tie-Out tests
cd backend
pytest tests/test_market_shocks.py -v

# Verify TypeScript & Vite production build
cd ../frontend
npm run build
```

---

## Mandatory Disclosures (PromptWaves Section 3 & 4.1)

- **Market Data Sources:** Live `.NS` equity prices, 2-year OHLCV series, sector peer benchmarks, and `^NSEI` (Nifty 50) history retrieved via `yfinance`; headlines via public financial RSS feeds (Economic Times Markets RSS / Google News India RSS), wrapped in a 5-minute TTL cache with `LIVE`/`CACHED` labeling for educational research use only.
- **LLM Models:** Configurable via `LLM_PROVIDER` (`gemini-2.5-flash-lite` / `gemini-2.5-flash`, Groq `llama-3.3-70b-versatile`, OpenAI `gpt-4o-mini`, or `deterministic-local` fallback).
- **AI Coding Assistant Disclosure:** Built with assistance from **Google Antigravity** (Gemini coding agent).
- **Regulatory Disclaimer:** Research and educational paper portfolio (`INR 10,00,000` virtual capital) only. Not SEBI-registered investment advice.
