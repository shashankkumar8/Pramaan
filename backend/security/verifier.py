from __future__ import annotations

import re
from datetime import datetime, timezone, timedelta
from typing import Tuple
from urllib.parse import urlsplit

from models import EvidenceDocument, QuarantineEntry, TrustTier

IST = timezone(timedelta(hours=5, minutes=30))

TIER_1_DOMAINS = {
    "nseindia.com", "bseindia.com", "rbi.org.in", "sebi.gov.in",
    "pib.gov.in", "finmin.gov.in", "mca.gov.in",
}
TIER_2_DOMAINS = {
    "economictimes.indiatimes.com", "livemint.com", "moneycontrol.com",
    "business-standard.com", "reuters.com", "bloomberg.com",
    "financialexpress.com", "cnbctv18.com", "ndtvprofit.com",
    "thehindubusinessline.com", "pti.in",
}
TIER_3_DOMAINS = {
    "t.me", "telegram.org", "whatsapp.com", "x.com", "twitter.com", "reddit.com",
}


def _host_matches(host: str, domains: set[str]) -> bool:
    return any(host == domain or host.endswith("." + domain) for domain in domains)


def classify_source_tier(source: str, title: str = "", url: str | None = None) -> TrustTier:
    """Classify a publisher from its URL host. A display label alone is never proof of provenance."""
    if not url:
        return "TIER_3"
    try:
        parsed = urlsplit(url.strip())
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            return "TIER_3"
        host = parsed.hostname.lower().rstrip(".")
    except ValueError:
        return "TIER_3"
    if _host_matches(host, TIER_3_DOMAINS):
        return "TIER_3"
    if _host_matches(host, TIER_1_DOMAINS):
        return "TIER_1"
    if _host_matches(host, TIER_2_DOMAINS):
        return "TIER_2"
    return "TIER_3"


HIGH_SEVERITY_RUMOUR_RE = re.compile(
    r"\b(fraud|scam|raid|ed\s+raid|cbi|arrest|bankrupt|bankruptcy|insolvency|default|delist|delisting|sebi\s+ban|whistleblower|siphoning|accounting\s+irregularit|trading\s+halt|insolvent)\b",
    re.IGNORECASE,
)


def now_ist_str() -> str:
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")


def _extract_keywords(text: str) -> set[str]:
    words = re.findall(r"[a-z]{4,}", text.lower())
    stop = {"that", "this", "with", "from", "have", "been", "were", "will", "company", "stock", "india", "share"}
    return {w for w in words if w not in stop}


def evaluate_trust_and_corroboration(
    docs: list[EvidenceDocument],
    injection_logs: list[QuarantineEntry],
) -> Tuple[list[EvidenceDocument], list[QuarantineEntry]]:
    """
    Enforces CaMeL/Spotlighting corroboration rules:
    - Tier 1 and Tier 2 docs with non-empty sanitized content are accepted.
    - Tier 3 docs are quarantined unless corroborated by >=1 Tier 1 or >=2 independent Tier 2 docs.
    """
    accepted: list[EvidenceDocument] = []
    quarantined: list[QuarantineEntry] = list(injection_logs)
    timestamp = now_ist_str()

    tier1_docs = [d for d in docs if d.source_tier == "TIER_1" and d.raw_text.strip()]
    tier2_docs = [d for d in docs if d.source_tier == "TIER_2" and d.raw_text.strip()]

    for doc in docs:
        if not doc.raw_text.strip():
            quarantined.append(
                QuarantineEntry(
                    doc_id=doc.doc_id,
                    title=doc.title,
                    source=doc.source,
                    source_tier=doc.source_tier,
                    reason="Document had no valid factual text remaining after prompt-injection stripping.",
                    matched_spans=[],
                    action="STRIPPED_INJECTION",
                    timestamp=timestamp,
                )
            )
            continue

        if doc.source_tier in ("TIER_1", "TIER_2"):
            accepted.append(doc)
            continue

        # Tier 3 corroboration check
        doc_kw = _extract_keywords(f"{doc.title} {doc.raw_text}")
        has_severity = bool(HIGH_SEVERITY_RUMOUR_RE.search(f"{doc.title} {doc.raw_text}"))

        t1_corroborated = any(
            len(doc_kw & _extract_keywords(f"{t1.title} {t1.raw_text}")) >= 3
            for t1 in tier1_docs
        )
        t2_corroborators = [
            t2
            for t2 in tier2_docs
            if len(doc_kw & _extract_keywords(f"{t2.title} {t2.raw_text}")) >= 3
        ]

        if t1_corroborated or len(t2_corroborators) >= 2:
            accepted.append(doc)
        else:
            severity_note = (
                "High-severity allegation detected without exchange or regulator confirmation. "
                if has_severity
                else ""
            )
            quarantined.append(
                QuarantineEntry(
                    doc_id=doc.doc_id,
                    title=doc.title,
                    source=doc.source,
                    source_tier=doc.source_tier,
                    reason=(
                        f"{severity_note}Unverified single-source claim held back pending exchange filing "
                        "or regulator confirmation (requires 1 Tier 1 or 2 independent Tier 2 sources)."
                    ),
                    matched_spans=[doc.raw_text[:180]],
                    action="QUARANTINED_UNCORROBORATED",
                    timestamp=timestamp,
                )
            )

    return accepted, quarantined
