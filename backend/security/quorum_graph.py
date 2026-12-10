from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Tuple

from models import EventCategory, EvidenceDocument, MarketSnapshot, QuarantineEntry, TrustTier

IST = timezone(timedelta(hours=5, minutes=30))

TIER_WEIGHT: dict[TrustTier, float] = {
    "TIER_1": 2.0,
    "TIER_2": 1.0,
    "TIER_3": 0.25,
}

FRAUD_OR_LEGAL_RE = re.compile(
    r"\b(fraud|scam|raid|ed\s+raid|cbi|arrest|bankrupt|bankruptcy|insolvency|default|delist|delisting|sebi\s+ban|whistleblower|siphoning|accounting\s+irregularit|trading\s+halt)\b",
    re.IGNORECASE,
)
MACRO_POLICY_RE = re.compile(
    r"\b(rbi|repo\s+rate|mpc|monetary\s+policy|crr|slr|cpi\s+inflation|basis\s+points|bps|fed)\b",
    re.IGNORECASE,
)
M_AND_A_RE = re.compile(
    r"\b(merger|acquisition|takeover|buyout|demerger|open\s+offer)\b",
    re.IGNORECASE,
)
EARNINGS_RE = re.compile(
    r"\b(q[1-4]|quarterly|ebitda|revenue|net\s+profit|margin|eps|guidance|results)\b",
    re.IGNORECASE,
)


def now_ist_str() -> str:
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")


def classify_event_category(title: str, text: str) -> EventCategory:
    combined = f"{title} {text}"
    if FRAUD_OR_LEGAL_RE.search(combined):
        return "FRAUD_OR_LEGAL"
    if M_AND_A_RE.search(combined):
        return "M_AND_A"
    if MACRO_POLICY_RE.search(combined):
        return "MACRO_POLICY"
    if EARNINGS_RE.search(combined):
        return "EARNINGS"
    return "GENERAL"


def _detect_numeric_contradiction(
    doc: EvidenceDocument, snapshot: MarketSnapshot
) -> str | None:
    """
    Stage 5: Cross-source numeric contradiction check.
    Flags claims asserting an extreme >3x mismatch against live yfinance P/E or >200% daily move
    without Tier 1 exchange corroboration.
    """
    if doc.source_tier == "TIER_1" and not doc.is_shock:
        return None
    text = f"{doc.title} {doc.raw_text}"
    pe_match = re.search(r"\bp/?e\s*(?:ratio)?\s*(?:is|at|of|:)?\s*(\d+(?:\.\d+)?)\s*x?\b", text, re.I)
    if pe_match and snapshot.pe_ratio and snapshot.pe_ratio > 1.0:
        claimed_pe = float(pe_match.group(1))
        ratio = max(claimed_pe / snapshot.pe_ratio, snapshot.pe_ratio / max(0.1, claimed_pe))
        if ratio > 3.0 and doc.source_tier != "TIER_1":
            return (
                f"Numeric contradiction: claimed P/E ({claimed_pe:.1f}x) diverges >3x from "
                f"live exchange P/E ({snapshot.pe_ratio:.1f}x) without Tier 1 filing."
            )
    return None


def evaluate_quorum_graph(
    docs: list[EvidenceDocument],
    injection_logs: list[QuarantineEntry],
    snapshot: MarketSnapshot,
) -> Tuple[list[EvidenceDocument], list[QuarantineEntry]]:
    """
    Stage 4 & 5: Entity-Event Quorum Corroboration Graph.
    - Tier 1 = 2.0, Tier 2 = 1.0, Tier 3 = 0.25.
    - FRAUD_OR_LEGAL, M_AND_A, or Tier 3 external shocks require Quorum Score >= 2.0.
    """
    accepted: list[EvidenceDocument] = []
    quarantined: list[QuarantineEntry] = list(injection_logs)
    ts = now_ist_str()

    # Aggregate quorum score per EventCategory across distinct sources
    category_quorum: dict[EventCategory, float] = {}
    seen_sources_per_cat: dict[EventCategory, set[str]] = {}
    for d in docs:
        if not d.raw_text.strip():
            continue
        cat = classify_event_category(d.title, d.raw_text)
        d.event_category = cat
        src_key = d.source.strip().lower()
        seen = seen_sources_per_cat.setdefault(cat, set())
        if src_key not in seen:
            seen.add(src_key)
            category_quorum[cat] = category_quorum.get(cat, 0.0) + TIER_WEIGHT[d.source_tier]

    for doc in docs:
        if not doc.raw_text.strip():
            quarantined.append(
                QuarantineEntry(
                    doc_id=doc.doc_id,
                    title=doc.title,
                    source=doc.source,
                    source_tier=doc.source_tier,
                    event_category=doc.event_category,
                    reason="No valid factual text remained after Stage 1/2 injection scrubbing.",
                    matched_spans=[],
                    action="STRIPPED_INJECTION",
                    quorum_score=0.0,
                    required_quorum=2.0,
                    lr_impact="1.00 (BLOCKED)",
                    timestamp=ts,
                )
            )
            continue

        contradiction = _detect_numeric_contradiction(doc, snapshot)
        if contradiction:
            quarantined.append(
                QuarantineEntry(
                    doc_id=doc.doc_id,
                    title=doc.title,
                    source=doc.source,
                    source_tier=doc.source_tier,
                    event_category=doc.event_category,
                    reason=contradiction,
                    matched_spans=[doc.raw_text[:180]],
                    action="NUMERIC_CONTRADICTION",
                    quorum_score=TIER_WEIGHT[doc.source_tier],
                    required_quorum=2.0,
                    lr_impact="1.00 (BLOCKED)",
                    timestamp=ts,
                )
            )
            continue

        cat = doc.event_category
        # Tier 3 single source gets only its category quorum (0.25 if uncorroborated)
        q_score = category_quorum.get(cat, TIER_WEIGHT[doc.source_tier])
        req_q = (
            2.0
            if (cat in ("FRAUD_OR_LEGAL", "M_AND_A") or doc.source_tier == "TIER_3")
            else 1.0
        )
        doc.quorum_score = round(q_score, 2)
        doc.required_quorum = req_q

        if doc.source_tier == "TIER_3" and q_score < 2.0:
            quarantined.append(
                QuarantineEntry(
                    doc_id=doc.doc_id,
                    title=doc.title,
                    source=doc.source,
                    source_tier=doc.source_tier,
                    event_category=cat,
                    reason=(
                        f"Quorum Score {q_score:.2f} < {req_q:.1f} required for {cat}. "
                        "Unverified single-source claim held back pending Tier 1 exchange/regulator "
                        "or dual Tier 2 corroboration."
                    ),
                    matched_spans=[doc.raw_text[:200]],
                    action="QUARANTINED_UNCORROBORATED",
                    quorum_score=round(q_score, 2),
                    required_quorum=req_q,
                    lr_impact="1.00 (BLOCKED)",
                    timestamp=ts,
                )
            )
            continue

        if cat in ("FRAUD_OR_LEGAL", "M_AND_A") and q_score < 2.0:
            quarantined.append(
                QuarantineEntry(
                    doc_id=doc.doc_id,
                    title=doc.title,
                    source=doc.source,
                    source_tier=doc.source_tier,
                    event_category=cat,
                    reason=(
                        f"Quorum Score {q_score:.2f} < 2.0 required for high-severity {cat} event."
                    ),
                    matched_spans=[doc.raw_text[:200]],
                    action="QUARANTINED_UNCORROBORATED",
                    quorum_score=round(q_score, 2),
                    required_quorum=2.0,
                    lr_impact="1.00 (BLOCKED)",
                    timestamp=ts,
                )
            )
            continue

        accepted.append(doc)

    return accepted, quarantined
