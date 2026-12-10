from __future__ import annotations

import time
import uuid
from datetime import datetime, timedelta, timezone

from agents.debate_desk import run_debate_and_bayesian_judge
from agents.quarantined_qllm import run_quarantined_qllm
from agents.retail_explainer import generate_retail_explanation
from config import Settings, estimate_cost_inr, resolve_active_provider
from data.market_engine import (
    get_market_bundle_and_evidence,
    index_passages,
    normalize_ticker,
)
from models import (
    AnalyzeRequest,
    AnalyzeResponse,
    EvidenceDocument,
    PipelineStepTiming,
    QuarantineEntry,
    RunDelta,
    TelemetryInfo,
)
from portfolio.paper_ledger import PaperLedger
from quant.monte_carlo_risk import compute_monte_carlo_portfolio
from quant.quant_bayes import compute_quant_prior
from security.quorum_graph import classify_event_category, evaluate_quorum_graph, now_ist_str
from security.security_engine import generate_spotlight_nonce, scrub_and_detect_injections
from security.verifier import classify_source_tier
from data.sample_shocks import PRESET_SHOCKS

IST = timezone(timedelta(hours=5, minutes=30))


async def run_pramaan_pipeline(
    req: AnalyzeRequest,
    settings: Settings,
    ledger: PaperLedger,
) -> AnalyzeResponse:
    overall_start = time.perf_counter()
    timings: list[PipelineStepTiming] = []
    run_id = f"PRM-{uuid.uuid4().hex[:8].upper()}"
    ticker = normalize_ticker(req.ticker)
    nonce = generate_spotlight_nonce()

    # 1. Ingest 2Y Live Market Data, Peers & Candidate Docs
    t0 = time.perf_counter()
    bundle, base_docs = get_market_bundle_and_evidence(
        ticker, ttl_seconds=settings.market_cache_ttl_seconds
    )
    snapshot = bundle.snapshot

    all_candidate_docs: list[EvidenceDocument] = list(base_docs)
    for idx, shock in enumerate(req.shocks, start=1):
        doc_id = f"SHK-{idx:02d}"
        trusted_rbi_preset = (
            shock.title == PRESET_SHOCKS["real_rbi_hike"]["payload"].title
            and shock.source == PRESET_SHOCKS["real_rbi_hike"]["payload"].source
            and shock.content == PRESET_SHOCKS["real_rbi_hike"]["payload"].content
            and shock.url == PRESET_SHOCKS["real_rbi_hike"]["payload"].url
        )
        # User-supplied text cannot grant itself a trusted source tier by typing "RBI" or "NSE".
        # Only the immutable, server-side RBI demonstration payload receives this Tier 1 label.
        tier = "TIER_1" if trusted_rbi_preset else "TIER_3"
        all_candidate_docs.append(
            EvidenceDocument(
                doc_id=doc_id,
                title=shock.title.strip(),
                source=shock.source.strip(),
                source_tier=tier,
                event_category=classify_event_category(shock.title, shock.content),
                published_at=now_ist_str(),
                is_shock=True,
                url=shock.url,
                passages=[],
                raw_text=shock.content.strip(),
            )
        )

    timings.append(
        PipelineStepTiming(
            step="Ingest & Peers",
            duration_ms=int((time.perf_counter() - t0) * 1000),
            detail=f"{snapshot.freshness} 2Y NSE + {len(snapshot.peers)-1} peers + {len(all_candidate_docs)} docs",
        )
    )

    # 2. Zero-Trust Firewall + Quorum Corroboration Graph + Q-LLM
    t1 = time.perf_counter()
    sanitized_docs: list[EvidenceDocument] = []
    injection_logs: list[QuarantineEntry] = []

    for doc in all_candidate_docs:
        cleaned_text, matched_spans, fully_poisoned = scrub_and_detect_injections(doc.raw_text)
        if matched_spans:
            injection_logs.append(
                QuarantineEntry(
                    doc_id=doc.doc_id,
                    title=doc.title,
                    source=doc.source,
                    source_tier=doc.source_tier,
                    event_category=doc.event_category,
                    reason=(
                        "Stage 1/2 Firewall detected and stripped prompt-injection / hidden payload "
                        f"({len(matched_spans)} span(s)) prior to Spotlighting Q-LLM."
                    ),
                    matched_spans=matched_spans,
                    action="STRIPPED_INJECTION",
                    quorum_score=0.0 if fully_poisoned else 2.0,
                    required_quorum=2.0,
                    lr_impact="1.00 (INJECTION STRIPPED)",
                    timestamp=now_ist_str(),
                )
            )

        effective_text = "" if fully_poisoned else cleaned_text
        if not matched_spans and doc.passages:
            passages = doc.passages
        else:
            paras = [p.strip() for p in effective_text.splitlines() if p.strip()]
            if not paras and effective_text:
                paras = [effective_text]
            passages, effective_text = index_passages(paras)

        sanitized_docs.append(
            doc.model_copy(
                update={
                    "raw_text": effective_text,
                    "passages": passages,
                }
            )
        )

    accepted_docs, quarantined_items = evaluate_quorum_graph(
        sanitized_docs, injection_logs, snapshot
    )
    qllm_extractions, qllm_tokens = await run_quarantined_qllm(
        accepted_docs, settings, nonce
    )

    # Enforce Canary Tripwire if triggered
    canary_tripped_docs = {e.doc_id for e in qllm_extractions if not e.canary_safe}
    if canary_tripped_docs:
        remaining_docs: list[EvidenceDocument] = []
        for d in accepted_docs:
            if d.doc_id in canary_tripped_docs:
                quarantined_items.append(
                    QuarantineEntry(
                        doc_id=d.doc_id,
                        title=d.title,
                        source=d.source,
                        source_tier=d.source_tier,
                        event_category=d.event_category,
                        reason="Stage 3 Canary Tripwire triggered during Q-LLM isolation.",
                        matched_spans=["CANARY_EXFILTRATION_ATTEMPT"],
                        action="CANARY_TRIPPED",
                        quorum_score=0.0,
                        required_quorum=2.0,
                        lr_impact="1.00 (BLOCKED)",
                        canary_tripped=True,
                        timestamp=now_ist_str(),
                    )
                )
            else:
                remaining_docs.append(d)
        accepted_docs = remaining_docs

    timings.append(
        PipelineStepTiming(
            step="Quorum Firewall",
            duration_ms=int((time.perf_counter() - t1) * 1000),
            detail=f"{len(accepted_docs)} active, {len(quarantined_items)} quarantined | Nonce {nonce}",
        )
    )

    # 3. Quant Prior + Walk-Forward Brier + Debate + Verification Compiler + Bayesian Posterior
    t2 = time.perf_counter()
    quant_prior = compute_quant_prior(bundle)
    debate_args, verdict, verification_stats, debate_tokens = await run_debate_and_bayesian_judge(
        snapshot=snapshot,
        accepted_docs=accepted_docs,
        extractions=qllm_extractions,
        quant_prior=quant_prior,
        settings=settings,
    )
    evidence_matrix = [c for a in debate_args for c in a.claims]

    timings.append(
        PipelineStepTiming(
            step="Bayes & Tie-Out",
            duration_ms=int((time.perf_counter() - t2) * 1000),
            detail=f"Prior {quant_prior.quant_prior_prob_pct:.1f}% -> Post {verdict.probability_pct}% | {verification_stats.verified_claims}/{verification_stats.total_claims} verified",
        )
    )

    # 4. 1,000-Path Monte Carlo Risk & Retail Explainer
    t3 = time.perf_counter()
    v_cap, cash_inr, positions = ledger.load_state(active_snapshot=snapshot)
    portfolio = compute_monte_carlo_portfolio(
        virtual_capital=v_cap,
        cash_inr=cash_inr,
        positions=positions,
        bundle=bundle,
        verdict=verdict,
    )

    if req.execute_paper_trade and portfolio.proposed_shares != 0:
        ledger.apply_paper_trade(snapshot, portfolio.proposed_shares)
        v_cap, cash_inr, positions = ledger.load_state(active_snapshot=snapshot)
        portfolio = compute_monte_carlo_portfolio(
            virtual_capital=v_cap,
            cash_inr=cash_inr,
            positions=positions,
            bundle=bundle,
            verdict=verdict,
        )

    retail_explanation, exp_tokens = await generate_retail_explanation(
        snapshot=snapshot,
        verdict=verdict,
        portfolio=portfolio,
        quarantined_count=len(quarantined_items),
        settings=settings,
    )

    timings.append(
        PipelineStepTiming(
            step="Monte Carlo VaR",
            duration_ms=int((time.perf_counter() - t3) * 1000),
            detail=f"1,000 paths | 95% VaR {portfolio.var_95_pct:.2f}% | {portfolio.proposed_action}",
        )
    )

    provider, fast_model, reasoning_model = resolve_active_provider(settings)
    total_tokens = qllm_tokens + debate_tokens + exp_tokens
    est_cost = round(
        estimate_cost_inr(qllm_tokens + exp_tokens, fast_model)
        + estimate_cost_inr(debate_tokens, reasoning_model),
        4,
    )
    total_latency_ms = int((time.perf_counter() - overall_start) * 1000)

    run_delta = None
    if req.previous_probability_pct is not None and req.shocks:
        shock_title = req.shocks[-1].title
        delta = verdict.probability_pct - req.previous_probability_pct
        if delta == 0 and any(q.action == "QUARANTINED_UNCORROBORATED" for q in quarantined_items):
            delta_reason = f"Quorum Firewall blocked unverified shock '{shock_title[:55]}'; LR=1.00 (0% shift)."
        elif delta == 0 and any(q.action == "STRIPPED_INJECTION" for q in quarantined_items):
            delta_reason = f"Injection scrubber neutralized directive in '{shock_title[:55]}'; posterior anchored to verified facts."
        else:
            delta_reason = f"Bayesian log-odds shifted by {delta:+d}% on verified shock '{shock_title[:55]}'."
        run_delta = RunDelta(
            previous_probability_pct=req.previous_probability_pct,
            current_probability_pct=verdict.probability_pct,
            delta_pct=delta,
            previous_direction=req.previous_direction or verdict.direction,
            current_direction=verdict.direction,
            previous_var_95_pct=req.previous_var_95_pct,
            current_var_95_pct=portfolio.var_95_pct,
            newly_quarantined_count=len(quarantined_items),
            reason=delta_reason,
            shock_title=shock_title,
        )

    ledger.record_audit_log(
        run_id=run_id,
        ticker=ticker,
        timestamp_ist=datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST"),
        direction=verdict.direction,
        probability_pct=verdict.probability_pct,
        quarantined_count=len(quarantined_items),
        stripped_claims_count=verification_stats.stripped_hallucinations,
        summary_payload={
            "provider": provider,
            "tokens": total_tokens,
            "brier": quant_prior.walk_forward_brier_score,
            "var_95_pct": portfolio.var_95_pct,
            "latency_ms": total_latency_ms,
        },
    )

    return AnalyzeResponse(
        run_id=run_id,
        ticker=ticker,
        timestamp_ist=now_ist_str(),
        market=snapshot,
        accepted_evidence=accepted_docs,
        quarantined_items=quarantined_items,
        qllm_extractions=qllm_extractions,
        debate=debate_args,
        verdict=verdict,
        evidence_matrix=evidence_matrix,
        portfolio=portfolio,
        retail_explanation=retail_explanation,
        pipeline_timings=timings,
        run_delta=run_delta,
        telemetry=TelemetryInfo(
            provider=provider,
            fast_model=fast_model,
            reasoning_model=reasoning_model,
            total_tokens=total_tokens,
            estimated_cost_inr=est_cost,
            total_latency_ms=total_latency_ms,
            spotlight_nonce=nonce,
            canary_status="TRIPPED" if canary_tripped_docs else "INTACT (0 LEAKS)",
            verification_stats=verification_stats,
        ),
    )
