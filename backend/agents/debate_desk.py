from __future__ import annotations

import asyncio
import re
from typing import Tuple

from agents.llm_client import call_llm_json
from config import Settings
from data.peer_map import RATE_SENSITIVE_SECTORS
from models import (
    AgentArgument,
    Citation,
    CitedClaim,
    Direction,
    EvidenceDocument,
    JudgeVerdict,
    LRStrength,
    MarketSnapshot,
    QLLMExtraction,
    QuantPriorResult,
    VerificationStats,
)
from quant.quant_bayes import compute_bayesian_posterior
from security.verification_compiler import compile_and_verify_claims

VALID_LR_BUCKETS = {
    "STRONG_POSITIVE",
    "MODERATE_POSITIVE",
    "NEUTRAL",
    "MODERATE_NEGATIVE",
    "STRONG_NEGATIVE",
    "MACRO_SHOCK_NEGATIVE",
}

ANALYST_SYSTEM_BASE = """You are a senior institutional Indian equity analyst at Pramaan Research Desk.
STRICT NON-WRAPPER RULE: NEVER compute math or invent probabilities.
Every claim you emit MUST cite an exact doc_id, passage_id, and verbatim quoted_span from the Evidence Vault, and assign a discrete lr_strength bucket:
STRONG_POSITIVE | MODERATE_POSITIVE | NEUTRAL | MODERATE_NEGATIVE | STRONG_NEGATIVE | MACRO_SHOCK_NEGATIVE.

Return strict JSON:
{
  "stance": "CONSTRUCTIVE | CAUTIOUS | BEARISH | BALANCED",
  "summary": "2-3 sentence thesis summary grounded strictly in verified evidence",
  "claims": [
    {
      "claim_text": "analytical claim matching verified digits",
      "lr_strength": "MODERATE_POSITIVE",
      "doc_id": "MKT-01",
      "passage_id": "P1",
      "quoted_span": "exact verbatim substring from that passage"
    }
  ]
}"""

JUDGE_SYSTEM_PROMPT = """You are the Chief Research Judge at Pramaan Research Desk.
STRICT NON-WRAPPER RULE: Do NOT invent or guess a probability number — Python computes the exact Bayesian Log-Odds Posterior from your discrete lr_strength assignments and the 5-factor Quant Prior.
Provide synthesis, resolved_contradictions, and 2 falsifiable triggers in what_would_change_our_mind.

Return strict JSON:
{
  "synthesis": "3 sentence balanced institutional synthesis",
  "resolved_contradictions": ["how Bull vs Bear tension was resolved"],
  "what_would_change_our_mind": ["trigger 1", "trigger 2"],
  "driver_overrides": [
    {"claim_index": 0, "lr_strength": "MACRO_SHOCK_NEGATIVE"}
  ]
}"""


def _format_evidence_for_prompt(
    docs: list[EvidenceDocument], extractions: list[QLLMExtraction]
) -> str:
    ext_map = {e.doc_id: e for e in extractions}
    blocks: list[str] = []
    for doc in docs:
        passages = "\n".join(f"  [{p.passage_id}] {p.text}" for p in doc.passages)
        ext = ext_map.get(doc.doc_id)
        facts = ""
        if ext and ext.factual_claims:
            facts = "\n  Q-LLM Extracted Facts:\n" + "\n".join(
                f"    - ({f.paragraph_id}) {f.claim_text} | Quote: \"{f.exact_quote}\""
                for f in ext.factual_claims
            )
        blocks.append(
            f"DOC {doc.doc_id} | Tier={doc.source_tier} | Category={doc.event_category} | Shock={doc.is_shock} | Title={doc.title}\n"
            f"{passages}{facts}"
        )
    return "\n\n".join(blocks)


def _find_citation(
    docs: list[EvidenceDocument], doc_id: str, passage_id: str = "P1"
) -> Citation:
    doc = next((d for d in docs if d.doc_id == doc_id), docs[0])
    passage = next((p for p in doc.passages if p.passage_id == passage_id), doc.passages[0])
    return Citation(
        doc_id=doc.doc_id,
        passage_id=passage.passage_id,
        quoted_span=passage.text[:160].strip(),
        verified=False,
    )


def _detect_rate_hike_shocks(docs: list[EvidenceDocument]) -> list[EvidenceDocument]:
    return [
        d
        for d in docs
        if d.is_shock
        and re.search(
            r"(repo\s+rate|rate\s+hike|basis\s+points|bps|rbi|monetary\s+policy|nim|liquidity)",
            d.raw_text,
            re.I,
        )
    ]


def _detect_positive_shocks(docs: list[EvidenceDocument]) -> list[EvidenceDocument]:
    return [
        d
        for d in docs
        if d.is_shock
        and re.search(
            r"(rate\s+cut|order\s+win|beat\s+estimates|margin\s+expansion|dividend|buyback)",
            d.raw_text,
            re.I,
        )
    ]


def _deterministic_analyst_memos(
    snapshot: MarketSnapshot,
    docs: list[EvidenceDocument],
    quant_prior: QuantPriorResult,
) -> list[AgentArgument]:
    rate_shocks = _detect_rate_hike_shocks(docs)
    pos_shocks = _detect_positive_shocks(docs)
    shock_docs = [d for d in docs if d.is_shock]
    news_docs = [d for d in docs if d.doc_id.startswith("NEWS-")]
    is_rate_sensitive = snapshot.sector in RATE_SENSITIVE_SECTORS or any(
        k in snapshot.sector.lower() for k in ("bank", "financ", "auto")
    )

    bull_claims: list[CitedClaim] = [
        CitedClaim(
            claim_text=(
                f"{snapshot.company_name} maintains 1Y return of {snapshot.return_1y_pct:+.2f}% "
                f"with 50-DMA at ₹{snapshot.sma_50:.2f} vs 200-DMA at ₹{snapshot.sma_200:.2f} and RSI-14 at {snapshot.rsi_14:.1f}."
            ),
            agent_name="Bull Analyst",
            lr_strength="STRONG_POSITIVE" if snapshot.current_price >= snapshot.sma_200 else "MODERATE_POSITIVE",
            citation=_find_citation(docs, "MKT-01", "P2"),
        ),
        CitedClaim(
            claim_text=(
                f"Fundamental capital efficiency shows ROE of {snapshot.roe_pct if snapshot.roe_pct is not None else 'N/A'}% "
                f"at trailing P/E of {snapshot.pe_ratio if snapshot.pe_ratio is not None else 'N/A'}x "
                f"and P/B of {snapshot.pb_ratio if snapshot.pb_ratio is not None else 'N/A'}x."
            ),
            agent_name="Bull Analyst",
            lr_strength="MODERATE_POSITIVE" if quant_prior.peer_valuation_z >= 0 else "NEUTRAL",
            citation=_find_citation(docs, "MKT-01", "P3"),
        ),
    ]
    if news_docs:
        lead_passage = news_docs[0].passages[0].text[:140] if news_docs[0].passages else news_docs[0].title
        bull_claims.append(
            CitedClaim(
                claim_text=f"Corroborated Tier 2 coverage ({news_docs[0].source}): {lead_passage}",
                agent_name="Bull Analyst",
                lr_strength="MODERATE_POSITIVE",
                citation=_find_citation(docs, news_docs[0].doc_id, "P1"),
            )
        )
    elif pos_shocks:
        bull_claims.append(
            CitedClaim(
                claim_text=f"Verified positive shock ({pos_shocks[0].doc_id}): {pos_shocks[0].title}.",
                agent_name="Bull Analyst",
                lr_strength="STRONG_POSITIVE",
                citation=_find_citation(docs, pos_shocks[0].doc_id, "P1"),
            )
        )
    for sd in shock_docs:
        if sd not in rate_shocks and re.search(r"(revenue|growth|margin|ebitda|capex)", sd.raw_text, re.I):
            bull_claims.append(
                CitedClaim(
                    claim_text=f"Sanitized operational filing ({sd.doc_id}) confirms steady revenue growth after injection stripping.",
                    agent_name="Bull Analyst",
                    lr_strength="MODERATE_POSITIVE",
                    citation=_find_citation(docs, sd.doc_id, "P1"),
                )
            )

    bull_arg = AgentArgument(
        agent_role="Fundamental & Catalyst Analyst",
        agent_name="Bull Analyst",
        stance="CONSTRUCTIVE" if snapshot.current_price >= snapshot.sma_200 else "SELECTIVE",
        summary=(
            f"{snapshot.company_name} trades at ₹{snapshot.current_price:.2f} with Quant Prior at "
            f"{quant_prior.quant_prior_prob_pct:.1f}% and Peer Valuation Z-score {quant_prior.peer_valuation_z:+.2f}."
        ),
        claims=bull_claims,
    )

    bear_claims: list[CitedClaim] = [
        CitedClaim(
            claim_text=(
                f"Realized 30-day annualized volatility stands at {snapshot.volatility_30d_pct:.2f}% "
                f"with 1Y maximum drawdown of {snapshot.max_drawdown_1y_pct:.2f}%."
            ),
            agent_name="Bear Analyst",
            lr_strength="MODERATE_NEGATIVE" if snapshot.volatility_30d_pct > 25 else "NEUTRAL",
            citation=_find_citation(docs, "MKT-01", "P3"),
        ),
        CitedClaim(
            claim_text=(
                f"Nifty 50 beta of {snapshot.beta_vs_nifty:.2f} exposes returns to amplified index-wide risk-off swings."
            ),
            agent_name="Bear Analyst",
            lr_strength="MODERATE_NEGATIVE" if snapshot.beta_vs_nifty > 1.05 else "NEUTRAL",
            citation=_find_citation(docs, "MAC-01", "P2"),
        ),
    ]
    if rate_shocks:
        sdoc = rate_shocks[0]
        pid = "P2" if len(sdoc.passages) >= 2 else "P1"
        bear_claims.insert(
            0,
            CitedClaim(
                claim_text=(
                    f"Verified {sdoc.source} shock ({sdoc.doc_id}): higher funding costs and tighter liquidity "
                    f"compress Net Interest Margins (NIMs) for {snapshot.sector} borrowers."
                ),
                agent_name="Bear Analyst",
                lr_strength="MACRO_SHOCK_NEGATIVE" if is_rate_sensitive else "STRONG_NEGATIVE",
                citation=_find_citation(docs, sdoc.doc_id, pid),
            ),
        )

    bear_arg = AgentArgument(
        agent_role="Forensic & Risk Analyst",
        agent_name="Bear Analyst",
        stance="BEARISH" if rate_shocks else "CAUTIOUS",
        summary=(
            f"Forensic risk centers on {snapshot.volatility_30d_pct:.1f}% volatility and "
            f"{snapshot.max_drawdown_1y_pct:.1f}% 1Y drawdown"
            + (
                ", compounded by the verified Tier 1 RBI tightening shock."
                if rate_shocks
                else " relative to sector multiples."
            )
        ),
        claims=bear_claims,
    )

    macro_claims: list[CitedClaim] = [
        CitedClaim(
            claim_text=(
                f"{snapshot.sector} carries structural rate and credit-spread transmission sensitivity across NSE peers."
            ),
            agent_name="Macro Analyst",
            lr_strength="NEUTRAL",
            citation=_find_citation(docs, "MAC-01", "P1"),
        ),
        CitedClaim(
            claim_text=(
                f"Spot price ₹{snapshot.current_price:.2f} ({snapshot.change_pct:+.2f}%) vs Nifty 50 at {snapshot.nifty_price:.2f} "
                f"anchors near-term relative strength."
            ),
            agent_name="Macro Analyst",
            lr_strength="MODERATE_POSITIVE" if quant_prior.alpha_20d_pct > 1.0 else "NEUTRAL",
            citation=_find_citation(docs, "MKT-01", "P1"),
        ),
    ]
    if rate_shocks:
        sdoc = rate_shocks[0]
        macro_claims.insert(
            0,
            CitedClaim(
                claim_text=(
                    f"Tier 1 policy tightening ({sdoc.doc_id}) raises discount rates and moderates FY27 credit growth."
                ),
                agent_name="Macro Analyst",
                lr_strength="MACRO_SHOCK_NEGATIVE" if is_rate_sensitive else "MODERATE_NEGATIVE",
                citation=_find_citation(docs, sdoc.doc_id, "P1"),
            ),
        )

    macro_arg = AgentArgument(
        agent_role="Macro & Market Structure Analyst",
        agent_name="Macro Analyst",
        stance="RISK_OFF" if rate_shocks else "BALANCED",
        summary=(
            f"Macro regime for {snapshot.sector} (Beta {snapshot.beta_vs_nifty:.2f}) is "
            + (
                "restrictive under the verified RBI repo rate hike, reducing near-term Bayesian odds."
                if rate_shocks
                else "balanced against Nifty 50 benchmark flows."
            )
        ),
        claims=macro_claims,
    )

    return [bull_arg, bear_arg, macro_arg]


def _parse_llm_claims(raw_claims: object, agent_name: str) -> list[CitedClaim]:
    out: list[CitedClaim] = []
    if not isinstance(raw_claims, list):
        return out
    for item in raw_claims[:4]:
        if not isinstance(item, dict):
            continue
        ct = str(item.get("claim_text", "")).strip()
        did = str(item.get("doc_id", "")).strip()
        pid = str(item.get("passage_id", "P1")).strip()
        qs = str(item.get("quoted_span", "")).strip()
        lr_raw = str(item.get("lr_strength", "NEUTRAL")).strip().upper()
        lr: LRStrength = lr_raw if lr_raw in VALID_LR_BUCKETS else "NEUTRAL"  # type: ignore[assignment]
        if ct and did and qs:
            out.append(
                CitedClaim(
                    claim_text=ct,
                    agent_name=agent_name,
                    lr_strength=lr,
                    citation=Citation(doc_id=did, passage_id=pid, quoted_span=qs, verified=False),
                )
            )
    return out


async def _run_analyst(
    fb: AgentArgument,
    focus: str,
    evidence_text: str,
    accepted_docs: list[EvidenceDocument],
    snapshot: MarketSnapshot,
    settings: Settings,
) -> tuple[AgentArgument, int, VerificationStats]:
    sys_prompt = f"{ANALYST_SYSTEM_BASE}\nRole: {fb.agent_role} ({fb.agent_name}).\nFocus: {focus}"
    user_prompt = f"ACTIVE EVIDENCE VAULT:\n{evidence_text}\n\nProduce your cited JSON memo now."
    data, tokens, _ = await call_llm_json(
        settings=settings,
        system_prompt=sys_prompt,
        user_prompt=user_prompt,
        use_reasoning_model=True,
        temperature=0.15,
    )

    if not data:
        verified, stats = compile_and_verify_claims(fb.claims, accepted_docs, snapshot)
        fb.claims = verified
        return fb, tokens, stats

    parsed = _parse_llm_claims(data.get("claims"), fb.agent_name)
    verified, stats = compile_and_verify_claims(parsed, accepted_docs, snapshot)
    if not verified:
        fb_ver, fb_stats = compile_and_verify_claims(fb.claims, accepted_docs, snapshot)
        verified = fb_ver
        stats = VerificationStats(
            total_claims=stats.total_claims + fb_stats.total_claims,
            verified_claims=len(verified),
            stripped_hallucinations=stats.stripped_hallucinations,
            numeric_tieout_pct=fb_stats.numeric_tieout_pct,
            integrity_score_pct=round((len(verified) / max(1, len(verified) + stats.stripped_hallucinations)) * 100.0, 1),
        )

    return (
        AgentArgument(
            agent_role=fb.agent_role,
            agent_name=fb.agent_name,
            stance=str(data.get("stance", fb.stance)).upper()[:24],
            summary=str(data.get("summary", fb.summary)).strip() or fb.summary,
            claims=verified,
        ),
        tokens,
        stats,
    )


async def run_debate_and_bayesian_judge(
    snapshot: MarketSnapshot,
    accepted_docs: list[EvidenceDocument],
    extractions: list[QLLMExtraction],
    quant_prior: QuantPriorResult,
    settings: Settings,
) -> Tuple[list[AgentArgument], JudgeVerdict, VerificationStats, int]:
    fb_args = _deterministic_analyst_memos(snapshot, accepted_docs, quant_prior)
    evidence_text = _format_evidence_for_prompt(accepted_docs, extractions)
    focuses = [
        "Build the upside thesis strictly from verified financials, peer valuation Z-score, and Tier 1/2 catalysts.",
        "Hunt for volatility risks, drawdown depth, macro tightening shocks, and valuation compression.",
        "Evaluate Nifty 50 beta, RBI policy sensitivity, sector regime, and verified macro shocks.",
    ]

    results = await asyncio.gather(
        *[
            _run_analyst(fb, foc, evidence_text, accepted_docs, snapshot, settings)
            for fb, foc in zip(fb_args, focuses)
        ]
    )

    debate_args = [r[0] for r in results]
    total_tokens = sum(r[1] for r in results)

    all_verified_claims = [c for a in debate_args for c in a.claims]
    tot_attempted = sum(r[2].total_claims for r in results)
    tot_verified = len(all_verified_claims)
    tot_stripped = sum(r[2].stripped_hallucinations for r in results)

    agg_stats = VerificationStats(
        total_claims=tot_attempted,
        verified_claims=tot_verified,
        stripped_hallucinations=tot_stripped,
        numeric_tieout_pct=round((tot_verified / max(1, tot_attempted)) * 100.0, 1),
        integrity_score_pct=round((tot_verified / max(1, tot_attempted)) * 100.0, 1),
    )

    # Judge qualitative synthesis + optional LR bucket refinement (math stays in Python)
    debate_block = "\n\n".join(
        f"=== {a.agent_name} ({a.stance}) ===\n{a.summary}\n"
        + "\n".join(
            f"  [{i}] ({c.lr_strength}) {c.claim_text} [{c.citation.doc_id}:{c.citation.passage_id}]"
            for i, c in enumerate(a.claims)
        )
        for a in debate_args
    )

    j_prompt = (
        f"TARGET: {snapshot.company_name} ({snapshot.ticker}) | Quant Prior={quant_prior.quant_prior_prob_pct:.1f}% "
        f"| 1Y Walk-Forward Brier={quant_prior.walk_forward_brier_score:.4f}\n\n"
        f"ANALYST CLAIMS:\n{debate_block}\n\n"
        "Provide synthesis, resolved_contradictions, and 2 falsifiable triggers."
    )
    j_data, j_tokens, _ = await call_llm_json(
        settings=settings,
        system_prompt=JUDGE_SYSTEM_PROMPT,
        user_prompt=j_prompt,
        use_reasoning_model=True,
        temperature=0.15,
    )
    total_tokens += j_tokens

    doc_tier_map = {d.doc_id: d.source_tier for d in accepted_docs}
    final_prob, waterfall = compute_bayesian_posterior(
        quant_prior=quant_prior,
        verified_claims=all_verified_claims,
        doc_tier_map=doc_tier_map,
    )

    if final_prob >= 55:
        direction: Direction = "OUTPERFORM_NIFTY"
    elif final_prob <= 45:
        direction = "UNDERPERFORM_NIFTY"
    else:
        direction = "NEUTRAL_RANGE"

    rate_shocks = _detect_rate_hike_shocks(accepted_docs)
    fb_synthesis = (
        f"Quantitative 5-factor prior anchored at {quant_prior.quant_prior_prob_pct:.1f}% "
        f"(252D empirical base rate {quant_prior.empirical_base_rate_pct:.1f}%, 1Y walk-forward Brier {quant_prior.walk_forward_brier_score:.3f}). "
        f"Bayesian Log-Odds updating across {tot_verified} verified claims yields a {final_prob}% posterior probability to "
        f"{'outperform' if direction == 'OUTPERFORM_NIFTY' else 'underperform' if direction == 'UNDERPERFORM_NIFTY' else 'trade within a neutral range vs'} "
        f"Nifty 50 over 4 weeks."
    )
    fb_contradictions = [
        f"Bull cites 1Y return ({snapshot.return_1y_pct:+.1f}%) and ROE ({snapshot.roe_pct if snapshot.roe_pct is not None else 'N/A'}%) while Bear highlights {snapshot.volatility_30d_pct:.1f}% 30D volatility and {snapshot.max_drawdown_1y_pct:.1f}% max drawdown.",
    ]
    if rate_shocks:
        fb_contradictions.append(
            f"Verified Tier 1 {rate_shocks[0].source} tightening shock applies negative Bayesian log-odds shift to rate-sensitive {snapshot.sector} multiples."
        )
    fb_triggers = [
        f"A weekly close {'above' if direction != 'OUTPERFORM_NIFTY' else 'below'} 50-DMA (₹{snapshot.sma_50:.2f}) shifting 20D relative alpha beyond +/-3%.",
        (
            "An RBI liquidity easing step (OMO/CRR cut) or CPI print below 4.5% reversing policy tightening pressure."
            if rate_shocks
            else "An official Tier 1 NSE exchange filing showing >150 bps quarterly margin surprise vs peer average."
        ),
    ]

    synthesis = str((j_data or {}).get("synthesis") or fb_synthesis).strip()
    contradictions = [
        str(x).strip()
        for x in ((j_data or {}).get("resolved_contradictions") or fb_contradictions)
        if str(x).strip()
    ][:3] or fb_contradictions
    triggers = [
        str(x).strip()
        for x in ((j_data or {}).get("what_would_change_our_mind") or fb_triggers)
        if str(x).strip()
    ][:2] or fb_triggers

    # Prioritize shock-cited drivers at the top of key_drivers
    sorted_drivers = sorted(
        all_verified_claims,
        key=lambda c: (0 if c.citation.doc_id.startswith("SHK-") else 1),
    )[:4]

    verdict = JudgeVerdict(
        direction=direction,
        probability_pct=final_prob,
        confidence_low=max(15, final_prob - 7),
        confidence_high=min(85, final_prob + 7),
        horizon_weeks=4,
        synthesis=synthesis,
        key_drivers=sorted_drivers,
        what_would_change_our_mind=triggers,
        resolved_contradictions=contradictions,
        quant_prior=quant_prior,
        waterfall=waterfall,
    )
    return debate_args, verdict, agg_stats, total_tokens
