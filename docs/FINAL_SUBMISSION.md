# Pramaan — Final Competition Submission

## 1. Project in one sentence

**Pramaan is an evidence-first Indian equity research workbench that converts a market event into a traceable case, showing what was accepted, what was quarantined, how claims were checked and how the quantitative risk view was produced.**

## 2. Problem

Fast-moving market information is fragmented across exchange releases, regulator communications, company updates, news feeds and social channels. A repeated headline can look like independent confirmation; an unverified allegation can be repeated as fact; and a fluent AI summary can make a weakly sourced claim appear more certain than it is.

Pramaan focuses on the investigation step between “I saw a market-moving claim” and “I understand what evidence supports it.” It does not attempt to replace a broker, official exchange terminal or professional research platform.

## 3. Proposed solution

The user selects a listed company, adds or chooses an event, and receives a structured research case with five inspectable layers:

1. **Input screening:** normalizes text and flags suspicious instruction-like payloads before model-assisted extraction.
2. **Provenance and corroboration:** classifies publisher domains using an allowlist and evaluates corroboration at the event level, counting a publisher host once. A source label typed by the user cannot make custom text trusted.
3. **Claim verification:** checks whether the cited passage supports the quoted span and whether claim numbers are present in that same passage. It stores a passage digest and offsets for inspection.
4. **Quantitative analysis:** computes market features and bounded forecast updates in Python rather than asking the LLM to invent financial calculations.
5. **Risk and explanation:** generates portfolio-risk scenarios for a virtual account and explains the output in analyst or first-time-investor language.

## 4. What is distinctive

- The interface makes evidence decisions visible instead of hiding them in generated prose.
- Duplicate publisher hosts do not add repeated quorum weight.
- Unrelated news in the same broad category is not allowed to corroborate a separate event merely because both mention “fraud” or “RBI”. The current conservative title-token matcher may miss paraphrased coverage; that trade-off is disclosed.
- Custom event text is unverified by default. A user-provided label such as “RBI official” cannot elevate trust.
- Numeric tie-out is restricted to the cited passage so an unrelated value in the market snapshot cannot validate a mismatched metric.
- Market fallback data is visibly labelled synthetic and is not presented as a real market observation.
- The public demo keeps paper portfolios and audit logs in separate browser-session ledgers; this is session separation, not account authentication.

## 5. Architecture

**Frontend:** React 19, TypeScript, Vite, Tailwind CSS 4, Recharts and Lucide icons.

**Backend:** Python 3.12, FastAPI, Pydantic, SQLite, NumPy, pandas, SciPy, scikit-learn and yfinance.

**Deployment:** one Docker image. The frontend is compiled in a Node build stage and served by FastAPI from the same origin. Render's Singapore region and `/health` check are configured in `render.yaml`.

The full flow is documented in [`TECHNICAL_ARCHITECTURE.md`](TECHNICAL_ARCHITECTURE.md).

## 6. Demonstration scenario

The built-in RBI example references the RBI Monetary Policy Statement dated 4 December 2026, which records a 50 bps increase from 5.50% to 6.00%. The source facts are linked to the official RBI release. The discussion of how rate changes could affect a bank is clearly labelled as an analytical hypothesis, not as a statement by the regulator.

The other demo cases are an unverified fraud rumour and a text payload containing prompt-injection instructions. They are adversarial test inputs, not claims about an actual company or event.

## 7. Validation

The repository includes regression tests for:
- The real RBI scenario's expected direction on a rate-sensitive bank within the synthetic/unit test fixture.
- Quarantine of a single-source fraud rumour.
- Prompt-injection screening.
- Numeric tie-out rejection for unsupported financial values.
- No promotion of a source from a typed label alone.
- Separation of unrelated event quorum and corroboration across distinct hosts.
- Browser-session ledger isolation.

CI also compiles the Python modules and builds the frontend. Results from the local environment are recorded in [`VALIDATION_REPORT.md`](VALIDATION_REPORT.md). A successful test suite does not prove that the model is accurate or that market-data providers are always available.

## 8. User impact and scope

The prototype is intended to help a student, retail learner or analyst-in-training ask better questions about a market event: Where did this come from? Is it repeated by independent sources? What exact text supports the claim? Which numbers tie out? Which model assumptions drive the result? What remains uncertain?

No measured user outcome, investment alpha or production-scale reliability is claimed. Those require independent evaluation and real-world user studies beyond this submission.

## 9. Limitations and mitigations

| Limitation | Current mitigation | Remaining work |
|---|---|---|
| Unofficial price feed | Freshness labels; synthetic fallback banner | Licensed data integration and independent data QA |
| Publisher labels can be spoofed | URL-host allowlist; custom text Tier 3 | Fetch and verify article text against the URL; signed primary-source ingestion |
| Event clustering can miss paraphrases | Conservative title-token overlap | Entity resolution and semantic event graph evaluation |
| Injection detection is pattern-based | Input sanitization, isolation and deterministic quant boundary | Red-team corpus from independent reviewers; model-specific evaluations |
| Citation matching can miss semantics | Same-passage number check and quote similarity | Unit, period, negation and metric ontology validation |
| Calibration sample is limited | Report diagnostics rather than claiming proven alpha | Larger point-in-time universe and leakage-controlled out-of-sample tests |
| Free-host local storage is ephemeral | Browser session separation and reset | Durable managed database and authenticated accounts |

## 10. Safety and regulatory position

Pramaan is an educational paper-trading prototype. It does not execute real trades, does not connect to brokerage accounts and is not registered with SEBI as a Research Analyst or Investment Adviser. Nothing in the application is a recommendation or solicitation to buy or sell securities. Data and model outputs can be wrong or stale.

## 11. Closing

Pramaan's core design principle is simple: **a market claim should not become a market conclusion until its evidence, uncertainty and quantitative assumptions can be inspected.** The product demonstrates a practical workflow around that principle while disclosing the limits that remain before any production or regulated use.

> Submission note: the uploaded project archive did not include a separate official problem-statement PDF or research paper. This submission is therefore grounded in the supplied repository and the public “Signal in the Noise” challenge context; it does not claim exact compliance with an unavailable detailed rubric.
