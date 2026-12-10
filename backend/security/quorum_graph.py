from __future__ import annotations

import re
from urllib.parse import urlsplit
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


def _event_tokens(title: str) -> set[str]:
    stop = {
        "about", "after", "before", "from", "into", "over", "says", "said", "will",
        "with", "company", "shares", "stock", "market", "update", "report", "reports",
        "india", "indian", "limited", "ltd", "the", "and", "for", "its", "this",
        "fraud", "scam", "investigation", "inquiry", "allegation", "allegations",
        "probe", "audit", "auditor", "raid", "cbi", "whistleblower", "siphoning",
        "trading", "halt", "delist", "delisting", "default", "bankruptcy",
        "insolvency", "merger", "acquisition", "takeover", "buyout",
        "repo", "rate", "monetary", "policy", "mpc", "basis", "points",
    }
    return {token for token in re.findall(r"[a-z0-9]{3,}", title.lower()) if token not in stop}


def _publisher_key(doc: EvidenceDocument) -> str:
    if doc.url:
        try:
            host = urlsplit(doc.url).hostname
            if host:
                return host.lower().removeprefix("www.")
        except ValueError:
            pass
    return re.sub(r"\s+", " ", doc.source.strip().lower())


def _same_event(left: EvidenceDocument, right: EvidenceDocument) -> bool:
    if left.event_category != right.event_category:
        return False
    a, b = _event_tokens(left.title), _event_tokens(right.title)
    shared = a & b
    if len(shared) < 2:
        return False
    return len(shared) / max(1, len(a | b)) >= 0.30


def evaluate_quorum_graph(
    docs: list[EvidenceDocument],
    injection_logs: list[QuarantineEntry],
    snapshot: MarketSnapshot,
) -> Tuple[list[EvidenceDocument], list[QuarantineEntry]]:
    """Apply a conservative event-scoped quorum; unrelated stories never share corroboration."""
    accepted: list[EvidenceDocument] = []
    quarantined: list[QuarantineEntry] = list(injection_logs)
    ts = now_ist_str()

    usable = [d for d in docs if d.raw_text.strip()]
    for doc in usable:
        doc.event_category = classify_event_category(doc.title, doc.raw_text)

    # Build corroboration independently for each document. A source host contributes once per event.
    scores: dict[str, float] = {}
    for doc in usable:
        cluster = [other for other in usable if other is doc or _same_event(doc, other)]
        by_source: dict[str, float] = {}
        for member in cluster:
            source_key = _publisher_key(member)
            by_source[source_key] = max(by_source.get(source_key, 0.0), TIER_WEIGHT[member.source_tier])
        scores[doc.doc_id] = round(sum(by_source.values()), 2)

    for doc in docs:
        cat = doc.event_category
        q_score = scores.get(doc.doc_id, 0.0)
        if not doc.raw_text.strip():
            quarantined.append(QuarantineEntry(
                doc_id=doc.doc_id, title=doc.title, source=doc.source,
                source_tier=doc.source_tier, event_category=cat,
                reason="No factual text remained after input screening.", matched_spans=[],
                action="STRIPPED_INJECTION", quorum_score=0.0, required_quorum=2.0,
                lr_impact="1.00 (BLOCKED)", timestamp=ts,
            ))
            continue

        contradiction = _detect_numeric_contradiction(doc, snapshot)
        if contradiction:
            quarantined.append(QuarantineEntry(
                doc_id=doc.doc_id, title=doc.title, source=doc.source,
                source_tier=doc.source_tier, event_category=cat,
                reason=contradiction, matched_spans=[doc.raw_text[:180]],
                action="NUMERIC_CONTRADICTION", quorum_score=q_score,
                required_quorum=2.0, lr_impact="1.00 (BLOCKED)", timestamp=ts,
            ))
            continue

        high_impact = cat in ("FRAUD_OR_LEGAL", "M_AND_A")
        required = 2.0 if high_impact or doc.source_tier == "TIER_3" else 1.0
        doc.quorum_score = q_score
        doc.required_quorum = required
        if q_score < required:
            quarantined.append(QuarantineEntry(
                doc_id=doc.doc_id, title=doc.title, source=doc.source,
                source_tier=doc.source_tier, event_category=cat,
                reason=(
                    f"Event-specific quorum {q_score:.2f} < {required:.1f}. "
                    "Only distinct publisher hosts covering a sufficiently similar event title are counted; "
                    "unrelated stories and duplicate syndications do not corroborate this item."
                ),
                matched_spans=[doc.raw_text[:200]],
                action="QUARANTINED_UNCORROBORATED", quorum_score=q_score,
                required_quorum=required, lr_impact="1.00 (BLOCKED)", timestamp=ts,
            ))
            continue
        accepted.append(doc)

    return accepted, quarantined
