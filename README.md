# Pramaan — Evidence Research Workbench

**Pramaan turns a market-moving event into an inspectable research case.** It combines source screening, event-specific corroboration, claim-to-passage checks, deterministic quantitative analysis and an educational paper-risk view for selected Indian equities.

The project is a competition prototype, not a broker, market-data terminal, registered research service or investment adviser. It places evidence and assumptions next to the analysis instead of presenting a single generated answer as unquestionable fact.

## Product workflow

1. Select a supported NSE ticker and inspect the market snapshot and freshness label.
2. Add an event using a built-in scenario or paste a custom excerpt.
3. Review accepted evidence, quarantined inputs, source tiers and the event-specific corroboration result.
4. Inspect the analyst debate, cited passages, numeric checks and deterministic quantitative prior.
5. Explore the educational paper portfolio and simulated risk outputs; switch to the first-time-investor explanation where useful.

## Why it is not a chat wrapper

The language model is used only for bounded text extraction and synthesis when a provider key is configured. The core calculations and gates execute in application code:

- `backend/security/security_engine.py` — input normalization and prompt-injection screening.
- `backend/security/verifier.py` — publisher-host allowlist classification; user-entered source labels do not authenticate a source.
- `backend/security/quorum_graph.py` — event-category classification, title-similarity clustering, distinct-publisher quorum and quarantine decisions.
- `backend/security/verification_compiler.py` — passage matching, numeric tie-out against the cited passage, and SHA-256 / character-offset metadata.
- `backend/quant/quant_bayes.py` — market-feature prior and bounded Bayesian update inputs.
- `backend/quant/monte_carlo_risk.py` — reproducible portfolio scenario simulation and risk summaries.
- `backend/portfolio/paper_ledger.py` — virtual positions, cash and audit records.

A numeric value elsewhere in a market snapshot cannot validate a mismatched number in a citation. A user typing “RBI” or “NSE” into a custom source field cannot promote their own text to a trusted source. Custom event text is treated as unverified; only the immutable built-in RBI scenario carries its server-side primary-source designation.

## Data sources and freshness

Market history and fundamentals are retrieved through `yfinance`, which is an unofficial interface and is subject to availability, data-quality and rate-limit constraints. RSS headlines are sourced from publisher feeds. Publisher classification uses the linked URL host and a conservative allowlist; unknown or redirected domains remain unverified. The app does not claim to fetch or independently authenticate every full article body.

The API distinguishes:

- `LIVE` — an upstream market-data fetch succeeded for the requested snapshot.
- `CACHED` — a previously fetched snapshot was reused within the cache window.
- `SYNTHETIC` — the app had to use illustrative fallback data. Synthetic data must not be interpreted as a current quote or historical observation.

The RBI example is based on the Reserve Bank of India's Monetary Policy Statement dated **4 December 2026**: the policy repo rate was raised by 50 basis points from **5.50% to 6.00%**. The scenario's discussion of potential bank effects is explicitly labelled as a research hypothesis, not an RBI statement. See [official RBI resolution](https://www.rbi.org.in/scriptS/BS_PressReleaseDisplay.aspx?prid=64116).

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

```bash
cd frontend
npm ci
npm run dev
```

Vite proxies the API to `http://localhost:8000` through the configuration in `frontend/vite.config.ts`. Open the local URL printed by Vite.

### Test and build

```bash
cd backend
python -m compileall -q .
python -m pytest -q
python evals/run_injection_eval.py

cd ../frontend
npm ci
npm run build
```

The GitHub Actions workflow runs Python compilation, the backend regression suite and the frontend production build on pushes and pull requests to `main`.

## Publish to GitHub (Windows PowerShell)

The prepared repository target is `https://github.com/shashankkumar8/Pramaan.git`. After extracting this archive, open PowerShell in the extracted `pramaan/` folder and run `powershell -ExecutionPolicy Bypass -File .\publish.ps1`. The script clones the existing remote first, copies the full source into that working tree, preserves its Git history, commits and pushes `main`. Git and GitHub authentication must be available on your computer.

## Deploy on Render

The root `Dockerfile` builds the React frontend and serves it from FastAPI in one container. `render.yaml` configures a Singapore-region free web service with `/health` as its health check. The runtime listens on Render's injected `$PORT`.

The free plan uses ephemeral local storage. Browser-session paper portfolios and audit logs can reset on restart, deploy or instance replacement. Do not use the demo for durable records. `LLM_PROVIDER=deterministic-local` is the default, so the app can run without external model credentials. Configure a provider key only if you want optional model-backed extraction and synthesis.

## Browser session and privacy model

A random opaque browser-session identifier is used to separate virtual paper-portfolio and audit state. It is not user authentication, identity verification or an access-control boundary for sensitive information. The demo does not request personal identity or brokerage credentials. Do not submit personal, confidential, client or material non-public information. Read [Privacy](frontend/src/pages/PrivacyPolicy.tsx) and [Terms](frontend/src/pages/TermsPage.tsx) before using the hosted demo.

## API

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/health` | Runtime health and provider mode |
| `GET` | `/api/presets` | Supported symbols and built-in scenarios |
| `POST` | `/api/analyze` | Run the research workflow |
| `POST` | `/api/shock` | Run the workflow with event scenarios |
| `GET` | `/api/portfolio` | Current browser-session paper portfolio |
| `POST` | `/api/portfolio/reset` | Reset that browser-session portfolio |
| `GET` | `/api/audit-logs` | Recent browser-session audit events |
| `GET` | `/api/download-source` | Download source bundle without runtime databases or environment files |

Browser clients send `X-Pramaan-Session` with a UUID. Direct API clients may send the same header or use the `pramaan_session` cookie set by the API.

## Known limitations (not hidden)

- The market-data interface is unofficial and may be stale, incomplete, unavailable or rate-limited.
- Publisher host classification does not prove that every displayed summary is a complete or unaltered copy of the linked article. Primary-source review is still required.
- Event corroboration uses a conservative title-token similarity heuristic; it can miss paraphrased reports or cluster stories that share wording. Treat the graph as a screening gate, not a semantic truth oracle.
- The hand-built injection corpus is a regression suite, not an independent security benchmark. Pattern-based screening cannot guarantee detection of every attack.
- Claim matching uses text similarity and numeric tie-out; it does not fully resolve metric semantics, time periods, units or all forms of negation.
- Walk-forward calibration is a diagnostic on the available data and sample; it does not establish predictive skill or future profitability.
- Monte Carlo outputs depend on estimated historical covariance, the selected lookback and simplifying assumptions. They do not model every gap, liquidity or regime-change risk.
- Browser-session isolation is not an authenticated multi-user account system. Free hosting may discard local session databases.
- Optional LLM outputs can be incomplete or wrong; deterministic checks do not make the prose infallible.

## Competition submission contents

- [`docs/FINAL_SUBMISSION.md`](docs/FINAL_SUBMISSION.md) — judge-facing product and technical submission.
- [`docs/TECHNICAL_ARCHITECTURE.md`](docs/TECHNICAL_ARCHITECTURE.md) — dataflow and trust boundaries.
- [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md) — reproducible short demonstration.
- [`docs/VALIDATION_REPORT.md`](docs/VALIDATION_REPORT.md) — test scope, results and environment caveats.
- [`docs/SOURCES.md`](docs/SOURCES.md) — external source links and attribution.

## Required disclosures

- Research and education only. No real-money trades are placed.
- Not registered with SEBI as a Research Analyst or Investment Adviser.
- Built with code-assistant support; contributors should disclose tools used in accordance with the competition's current rules.
- No claim of guaranteed investment performance, regulatory approval, institutional data access or superiority over commercial platforms is made.
