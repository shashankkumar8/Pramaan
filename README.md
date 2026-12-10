# Pramaan — Evidence-First Equity Research Workbench

> **A research case should be inspectable before it becomes a conclusion.**

Pramaan is a competition-built research workbench for exploring market-moving events affecting selected Indian equities. It combines source screening, event-specific corroboration, claim-to-passage checks, deterministic quantitative analysis, scenario simulation and an educational paper portfolio in one interface.

It is designed to make the *reasoning trail* visible: what was accepted, what was quarantined, which publishers corroborate an event, where a claim appears in its cited passage, which numerical checks ran, and which assumptions drive the quantitative output.

**Status:** research/education prototype. It is not a broker, trading terminal, SEBI-registered Research Analyst, Investment Adviser or investment recommendation service. It does not place real-money trades.

## What makes Pramaan different

Pramaan is not a chat interface wrapped around market data. Core trust and calculation decisions run in application code:

| Layer | Implementation | What it does |
|---|---|---|
| Input firewall | `backend/security/security_engine.py` | Normalizes untrusted text and screens prompt-injection patterns. |
| Publisher screening | `backend/security/verifier.py` | Classifies publisher hosts conservatively; a user-entered source label cannot authenticate custom text. |
| Event corroboration | `backend/security/quorum_graph.py` | Groups related headlines, screens event categories and checks distinct-publisher corroboration. |
| Claim verification | `backend/security/verification_compiler.py` | Checks cited-passage support, numerical tie-outs and records SHA-256/character-offset metadata. |
| Quantitative prior | `backend/quant/quant_bayes.py` | Computes market-feature priors and bounded Bayesian update inputs. |
| Scenario risk | `backend/quant/monte_carlo_risk.py` | Runs reproducible portfolio scenario simulations and summarizes risk. |
| Paper ledger | `backend/portfolio/paper_ledger.py` | Tracks virtual cash, positions and audit records without routing trades. |

A number elsewhere in a market snapshot cannot validate a mismatched number in a citation. Repeated syndication from one publisher is not independent corroboration. Unknown or user-supplied sources remain unverified.

## Product workflow

1. **Choose a supported NSE ticker.** Inspect the market snapshot and its freshness label.
2. **Select or add an event.** Use a built-in scenario or submit a custom excerpt, which remains unverified input.
3. **Inspect the evidence matrix.** Review accepted sources, quarantined inputs, publisher tiers and event-specific corroboration.
4. **Challenge the thesis.** Examine the analyst debate, cited passages, numeric checks and deterministic quantitative prior.
5. **Explore risk, not promises.** Run educational scenario simulations and inspect the virtual paper portfolio.
6. **Understand the result.** Use the first-time-investor explainer to translate technical concepts into plain language.

## Data sources and freshness

- Market history and fundamentals use `yfinance`, an unofficial interface subject to availability, data-quality limitations and rate limits.
- Headlines are collected from publisher RSS feeds.
- Publisher classification uses the linked URL host and a conservative allowlist. Unknown or redirected domains remain unverified.
- The application does not claim to retrieve and independently authenticate every full article body.

The API labels market-data provenance as:

- **LIVE** — an upstream market-data fetch succeeded for the requested snapshot.
- **CACHED** — a previously fetched snapshot was reused within the cache window.
- **SYNTHETIC** — illustrative fallback data was used. It is not a current quote or observed historical value.

The built-in RBI scenario references the Reserve Bank of India's Monetary Policy Statement dated **4 December 2026**. The scenario's discussion of potential bank effects is a research hypothesis, not an RBI statement. See the [official RBI release](https://www.rbi.org.in/scriptS/BS_PressReleaseDisplay.aspx?prid=64116).

## Architecture

```text
React + TypeScript (Vite)
        |
        | same-origin /api requests
        v
FastAPI application
  |-- input firewall and source screening
  |-- event-specific corroboration graph
  |-- claim / passage / numeric verification
  |-- bounded analyst synthesis (optional LLM)
  |-- deterministic Bayesian and Monte Carlo analysis
  |-- session-scoped paper ledger and audit events
        |
        v
Market feeds (yfinance) + publisher RSS feeds

Docker: build frontend assets -> serve assets and API from FastAPI
```

The LLM is optional. The default Render configuration uses `LLM_PROVIDER=deterministic-local`, so the application can run without model-provider credentials. When configured, a model is used for bounded extraction and synthesis; it does not replace the deterministic evidence and quantitative gates.

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Vite proxies API requests to `http://localhost:8000`. Open the local URL printed by Vite.

### Validate

```bash
cd backend
python -m compileall -q .
python -m pytest -q
python evals/run_injection_eval.py

cd ../frontend
npm ci
npm run build
```

The GitHub Actions workflow in `.github/workflows/ci.yml` runs Python compilation, backend tests and the frontend production build on pushes and pull requests.

## Deployment

The repository includes a root `Dockerfile` and `render.yaml`.

- Runtime: multi-stage Docker build (Node frontend build + Python/FastAPI runtime).
- Region: Singapore.
- Health check: `/health`.
- Port: Render's injected `PORT` (defaults to 10000 locally).
- Default model mode: deterministic local.
- Local database path: `/tmp/pramaan/default.db`.

**Storage warning:** the Render free plan uses ephemeral local storage. Session ledgers and audit history can be lost on restart, redeploy or instance replacement. Do not use the demo for durable financial records.

## API surface

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/health` | Runtime health and provider mode |
| `GET` | `/api/presets` | Supported symbols and built-in scenarios |
| `POST` | `/api/analyze` | Run the research workflow |
| `POST` | `/api/shock` | Run analysis with event scenarios |
| `GET` | `/api/portfolio` | Current browser-session paper portfolio |
| `POST` | `/api/portfolio/reset` | Reset the current paper portfolio |
| `GET` | `/api/audit-logs` | Recent browser-session audit events |
| `GET` | `/api/download-source` | Download a source bundle excluding runtime databases and environment files |

Browser clients send `X-Pramaan-Session` with a UUID. Direct API clients may use the same header or the `pramaan_session` cookie set by the API. This identifier separates demo state; it is **not authentication**.

## Competition and technical documents

- [Final judge submission](docs/FINAL_SUBMISSION.md)
- [Technical architecture](docs/TECHNICAL_ARCHITECTURE.md)
- [Demo script](docs/DEMO_SCRIPT.md)
- [Validation report](docs/VALIDATION_REPORT.md)
- [Sources and attribution](docs/SOURCES.md)

## Known limitations and responsible use

- The market-data interface is unofficial and may be stale, incomplete, unavailable or rate-limited.
- Publisher-host classification does not prove every displayed summary is a complete or unaltered copy of the linked article. Human review of primary sources remains necessary.
- Event corroboration uses conservative title-token similarity heuristics. It can miss paraphrases or group similarly worded but distinct stories; it is a screening gate, not a truth oracle.
- The injection corpus is a regression suite, not an independent security benchmark. Pattern-based screening cannot guarantee detection of every attack.
- Claim matching uses text similarity and numeric tie-out. It does not fully resolve metric semantics, time periods, units or every form of negation.
- Walk-forward calibration on limited available samples does not establish predictive skill or future profitability.
- Monte Carlo outputs depend on historical covariance, lookback choice and simplifying assumptions; they do not model every gap, liquidity event or regime change.
- Browser-session isolation is not an authenticated multi-user account system. Free hosting may discard local session databases.
- Optional model output can be incomplete or wrong. Deterministic checks do not make generated prose infallible.

## Privacy and compliance

The demo does not request identity or brokerage credentials. Do not submit personal, confidential, client or material non-public information. Review [Privacy Policy](frontend/src/pages/PrivacyPolicy.tsx) and [Terms](frontend/src/pages/TermsPage.tsx).

- Research and education only; no real-money trades are placed.
- Not registered with SEBI as a Research Analyst or Investment Adviser.
- No claim of guaranteed investment performance, regulatory approval, institutional data access or superiority over commercial platforms is made.
- Contributors should disclose code-assistant use in accordance with the competition's current rules.

---

**Pramaan — Evidence before conviction.**
