# Validation Report

**Repository state:** final review pass dated 10 December 2026.

## Test coverage in the repository

- Market-shock workflow regression tests.
- Prompt-injection corpus tests, including false-positive checks and hidden-Unicode cases.
- Numeric tie-out test for an unsupported valuation claim.
- Publisher-host classification tests.
- Event-specific quorum tests for unrelated stories and corroborating reports from distinct hosts.
- Browser-session ledger isolation tests.
- Python compilation and frontend production build in CI.

## Local execution status in the current editing environment

- `python -m compileall -q backend`: **passed**.
- Focused local regression set (`test_session_isolation.py`, `test_evidence_integrity.py`, and `test_injection_eval.py`, excluding the market-feed fallback test): **12 passed** after adding an explicit persisted-session retention test.
- `tests/test_market_shocks.py` and the market-feed fallback test could not be collected/run because `feedparser` and `yfinance` are not installed. Installing them failed because package-index DNS/network access was unavailable. `google-genai` is also absent, so the complete dependency-backed pipeline suite is not claimed as passing.
- `npm ci`: **not completed** because package-network access was unavailable (DNS resolution failed in this environment).
- `npm run build`: **not verified** locally because `npm ci` could not complete.
- The standalone injection evaluator: **30/30 attack cases flagged; 0/20 benign cases wrongly flagged**. This is the repository corpus only, not an independent security benchmark.
- GitHub Actions workflow: added to run the full dependency install, backend test suite and frontend production build after publication. A successful local run is not claimed in advance.

## Release gate before a live competition demonstration

1. Wait for GitHub Actions `CI` on `main` to pass.
2. Verify Render deploy status becomes `live`.
3. Open `/health` and `/desk` on the deployed URL.
4. Confirm market freshness label and do not present synthetic prices as live.
5. Execute all three demo scenarios and inspect the evidence/quarantine/citation views.
6. Check browser-session portfolio separation in two fresh browser sessions.
7. Confirm the public service has no secret keys in source control and uses only intended environment variables.
