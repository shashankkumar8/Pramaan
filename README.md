# Pramaan — Evidence Research Workbench

Pramaan is an evidence-first Indian-equity research workbench. It turns a market-moving event into an inspectable research case: source screening, event-specific corroboration, claim-to-passage checks, deterministic quantitative analysis, and an educational paper-risk view.

The complete, runnable source project—including backend, React frontend, tests, documentation and the final competition submission—is packaged in [Pramaan_Final_Release.zip](./Pramaan_Final_Release.zip).

## Why Pramaan

- A typed publisher label cannot promote custom text to a trusted source tier.
- Repeated syndication from one publisher does not count as independent corroboration.
- Unrelated event stories are not combined into a category-wide quorum.
- Numeric citation checks are tied to the cited passage, not unrelated market values.
- Synthetic fallback data is labelled and must not be treated as live or observed history.
- Anonymous browser sessions use separate, bounded demo ledgers; this is not account authentication.

## Run locally

1. Download and extract `Pramaan_Final_Release.zip`.
2. Open the extracted `pramaan/` folder.
3. Follow the README in that folder for Python 3.12 backend and React/Vite frontend setup.

The archive includes the judge-facing submission, architecture notes, demo walkthrough, source references and validation report under `docs/`.

## Deployment

This repository includes a root Dockerfile and Render Blueprint. The Dockerfile extracts the versioned source archive, builds the React frontend, and serves it from FastAPI in one container. Render is configured for a Singapore-region free web service with `/health` as the readiness endpoint.

## Limitations

Pramaan is a competition prototype for research and education. It is not a broker, a registered SEBI Research Analyst or Investment Adviser, and does not execute real-money trades. Market history uses an unofficial interface and may be stale, rate-limited or unavailable. Event matching and injection screening are conservative heuristics—not proofs of truth or complete security. Free-host local state is ephemeral. Model-generated text can still be wrong.

**Demo principle:** a market claim should not become a market conclusion until its evidence, uncertainty and quantitative assumptions can be inspected.
