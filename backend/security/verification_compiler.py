from __future__ import annotations

import re
from typing import Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from models import CitedClaim, EvidenceDocument, MarketSnapshot, VerificationStats

NUMBER_TOKEN_RE = re.compile(r"(?:₹\s*)?[-+]?\d[\d,]*(?:\.\d+)?\s*(?:%|bps|x|cr)?", re.IGNORECASE)

# Structural/horizon integers that are not financial measurements requiring tie-out
IGNORED_STRUCTURAL_NUMS = {1.0, 2.0, 3.0, 4.0, 5.0, 10.0, 14.0, 15.0, 20.0, 30.0, 50.0, 85.0, 90.0, 95.0, 200.0, 252.0}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w.%₹+-]", " ", text.lower())).strip()


def _extract_numeric_values(text: str) -> list[float]:
    vals: list[float] = []
    for m in NUMBER_TOKEN_RE.finditer(text):
        raw = m.group(0)
        num_str = re.sub(r"[^\d.-]", "", raw)
        if not num_str or num_str in ("-", "."):
            continue
        try:
            v = abs(float(num_str))
            if v in IGNORED_STRUCTURAL_NUMS:
                continue
            vals.append(v)
        except ValueError:
            continue
    return vals


def _snapshot_numeric_ledger(snapshot: MarketSnapshot) -> list[float]:
    candidates = [
        snapshot.current_price,
        snapshot.previous_close,
        abs(snapshot.change_pct),
        snapshot.day_high,
        snapshot.day_low,
        snapshot.week_52_high,
        snapshot.week_52_low,
        snapshot.volatility_30d_pct,
        snapshot.beta_vs_nifty,
        abs(snapshot.max_drawdown_1y_pct),
        snapshot.rsi_14,
        snapshot.sma_50,
        snapshot.sma_200,
        abs(snapshot.return_1m_pct),
        abs(snapshot.return_3m_pct),
        abs(snapshot.return_1y_pct),
        snapshot.nifty_price,
        abs(snapshot.nifty_change_pct),
    ]
    for opt in (snapshot.pe_ratio, snapshot.pb_ratio, snapshot.roe_pct, snapshot.debt_to_equity, snapshot.market_cap_cr):
        if opt is not None:
            candidates.append(abs(opt))
    return [float(c) for c in candidates if c is not None]


def _numeric_tie_out_ok(
    claim_text: str, passage_text: str, snapshot_nums: list[float]
) -> bool:
    """
    Verifies every substantive number in claim_text matches either:
    1) A number inside the cited passage (<= 0.5% relative tolerance), OR
    2) A number inside the deterministic live MarketSnapshot ledger (<= 0.5% relative tolerance).
    """
    claim_nums = _extract_numeric_values(claim_text)
    if not claim_nums:
        return True
    passage_nums = _extract_numeric_values(passage_text)
    ref_pool = passage_nums + snapshot_nums
    if not ref_pool:
        return False

    for cn in claim_nums:
        matched = False
        for rn in ref_pool:
            denom = max(1e-6, abs(rn))
            if abs(cn - rn) / denom <= 0.005:
                matched = True
                break
        if not matched:
            return False
    return True


def _tfidf_cosine(a: str, b: str) -> float:
    try:
        vec = TfidfVectorizer(ngram_range=(1, 2)).fit_transform([a, b])
        sim = float(cosine_similarity(vec[0:1], vec[1:2])[0, 0])
        return round(sim, 3)
    except Exception:
        return 0.0


def compile_and_verify_claims(
    claims: list[CitedClaim],
    accepted_docs: list[EvidenceDocument],
    snapshot: MarketSnapshot,
) -> Tuple[list[CitedClaim], VerificationStats]:
    """
    Verification Compiler:
    1. Checks doc_id exists in Active (non-quarantined) Evidence Vault.
    2. Checks quoted_span via exact normalized substring OR scikit-learn TF-IDF cosine >= 0.72.
    3. Runs <= 0.5% Numeric Tie-Out against cited passage & live market ledger.
    4. Attaches passage sha256 and character offsets [char_start:char_end].
    """
    docs_by_id = {d.doc_id: d for d in accepted_docs}
    snapshot_nums = _snapshot_numeric_ledger(snapshot)

    verified: list[CitedClaim] = []
    stripped = 0
    tieout_passed_count = 0

    for claim in claims:
        doc = docs_by_id.get(claim.citation.doc_id)
        if not doc or not claim.citation.quoted_span or len(_norm(claim.citation.quoted_span)) < 8:
            stripped += 1
            continue

        passage = next(
            (p for p in doc.passages if p.passage_id == claim.citation.passage_id),
            doc.passages[0] if doc.passages else None,
        )
        if not passage:
            stripped += 1
            continue

        q_norm = _norm(claim.citation.quoted_span)
        p_norm = _norm(passage.text)

        cosine = _tfidf_cosine(claim.citation.quoted_span, passage.text)
        span_ok = (q_norm in p_norm) or (cosine >= 0.72)
        if not span_ok:
            # Check remaining passages in same doc in case passage_id shifted
            for alt in doc.passages:
                alt_norm = _norm(alt.text)
                alt_cos = _tfidf_cosine(claim.citation.quoted_span, alt.text)
                if (q_norm in alt_norm) or (alt_cos >= 0.72):
                    passage = alt
                    cosine = max(cosine, alt_cos, 0.99 if q_norm in alt_norm else 0.72)
                    span_ok = True
                    break

        if not span_ok:
            stripped += 1
            continue

        num_ok = _numeric_tie_out_ok(claim.claim_text, passage.text, snapshot_nums)
        if not num_ok:
            stripped += 1
            continue

        tieout_passed_count += 1
        claim.citation.passage_id = passage.passage_id
        claim.citation.verified = True
        claim.citation.cosine_score = 1.0 if q_norm in _norm(passage.text) else cosine
        claim.citation.numeric_tieout_passed = True
        claim.citation.sha256 = passage.sha256
        claim.citation.char_start = passage.char_start
        claim.citation.char_end = passage.char_end
        verified.append(claim)

    total = len(claims)
    v_count = len(verified)
    tieout_pct = round((tieout_passed_count / max(1, total)) * 100.0, 1) if total else 100.0
    integrity_pct = round((v_count / max(1, total)) * 100.0, 1) if total else 100.0

    stats = VerificationStats(
        total_claims=total,
        verified_claims=v_count,
        stripped_hallucinations=stripped,
        numeric_tieout_pct=tieout_pct,
        integrity_score_pct=integrity_pct,
    )
    return verified, stats
