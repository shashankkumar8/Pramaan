# Technical Architecture

## High-level flow

```text
Ticker + event input
        |
        v
Market snapshot and RSS collection -----> freshness label (LIVE / CACHED / SYNTHETIC)
        |
        v
Input normalisation and injection screening
        |
        v
Publisher-host classification and event-specific quorum
        |                         |
        | accepted                +----> quarantine log
        v
Bounded fact extraction / debate synthesis (optional LLM provider)
        |
        v
Claim verifier: passage match + same-passage numeric tie-out + digest/offset
        |
        v
Deterministic quant prior and bounded Bayesian update
        |
        v
Portfolio covariance simulation + virtual paper ledger
        |
        v
Analyst / retail explanation + audit view
```

## Trust boundaries

- Custom event text is user-controlled and receives Tier 3 by default. A label in a form field cannot raise its tier.
- News source tiers are based on the hostname of the linked URL, not merely a source string. Redirects and unknown hosts are conservative/unverified.
- The built-in RBI preset is a fixed server-side example with a primary-source URL; the exact payload must match the server definition to receive its seeded Tier 1 designation.
- User text is screened before any optional LLM extraction. The LLM output is not the source of numeric portfolio calculations.
- The verification compiler checks the claim's numerical values against the cited passage itself; it does not search a broad pool of unrelated market values.
- Quorum is computed per semantically similar title cluster and publisher host, not by adding every story in an event category.

## Quantitative layer

`quant_bayes.py` derives a set of market indicators from the selected price history and produces the prior used by the debate/judge stage. The output is constrained by application-level bounds. This is a model output, not a calibrated investment forecast guarantee.

`monte_carlo_risk.py` simulates correlated portfolio paths using the estimated return covariance. Its outputs are conditional on sample period, estimated covariance, holdings, random seed and other simplifying assumptions. They should be read as scenario diagnostics rather than loss limits.

## Paper account isolation

The browser creates a random UUID in `sessionStorage` and sends it as `X-Pramaan-Session`. The API validates its UUID format, hashes it, and maps it to a separate SQLite file. Direct API clients can use the opaque HTTP-only cookie. The identifier does not authenticate a person and is not a boundary for confidential information. The service caps retained session files and free Render disk is ephemeral.

## Deployment topology

- Docker stage 1: install Node dependencies and build the React app.
- Docker stage 2: install Python dependencies, copy backend and built frontend assets, run as a non-root application user.
- FastAPI serves API routes and the compiled SPA from a single origin.
- Render injects `PORT`; the container binds to `0.0.0.0:${PORT}`.
- `/health` gives a small side-effect-free readiness response.
