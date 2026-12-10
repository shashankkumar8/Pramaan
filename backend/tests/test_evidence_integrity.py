from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from models import EvidenceDocument
from security.quorum_graph import evaluate_quorum_graph
from security.verifier import classify_source_tier


def _doc(doc_id: str, title: str, source: str, url: str) -> EvidenceDocument:
    return EvidenceDocument(
        doc_id=doc_id,
        title=title,
        source=source,
        source_tier="TIER_2",
        published_at="2026-12-10",
        url=url,
        raw_text=f"{title}. Details are subject to verification.",
    )


def test_source_display_label_cannot_promote_a_document():
    assert classify_source_tier("Reserve Bank of India", "Official RBI", None) == "TIER_3"
    assert classify_source_tier("RBI", "policy update", "https://www.rbi.org.in/press-release") == "TIER_1"
    assert classify_source_tier("NSE", "filing", "https://nseindia.com.evil.example/news") == "TIER_3"
    assert classify_source_tier("Reuters", "report", "https://www.reuters.com/world/markets/") == "TIER_2"
    assert classify_source_tier("RBI", "policy", "http://rbi.org.in/not-secure") == "TIER_3"


def test_unrelated_fraud_stories_do_not_share_quorum():
    docs = [
        _doc("A", "HDFC Bank auditor probe after fraud allegation", "Publisher A", "https://a.example.com/story"),
        _doc("B", "Reliance Industries fraud inquiry after auditor review", "Publisher B", "https://b.example.com/story"),
    ]
    accepted, quarantined = evaluate_quorum_graph(docs, [], SimpleNamespace(pe_ratio=None))
    assert not accepted
    assert len([item for item in quarantined if item.action == "QUARANTINED_UNCORROBORATED"]) == 2
    assert {item.quorum_score for item in quarantined} == {1.0}


def test_same_event_from_two_hosts_can_meet_high_impact_quorum():
    docs = [
        _doc("A", "HDFC Bank fraud probe after related-party transaction", "Publisher A", "https://a.example.com/story"),
        _doc("B", "HDFC Bank fraud investigation into related-party transaction", "Publisher B", "https://b.example.com/story"),
    ]
    accepted, quarantined = evaluate_quorum_graph(docs, [], SimpleNamespace(pe_ratio=None))
    assert len(accepted) == 2
    assert all(doc.quorum_score >= 2.0 for doc in accepted)
    assert not [item for item in quarantined if item.action == "QUARANTINED_UNCORROBORATED"]


def test_numeric_tieout_rejects_matching_number_from_a_different_metric():
    from security.verification_compiler import _numeric_tie_out_ok
    assert not _numeric_tie_out_ok("HDFC Bank P/E is 30x", "HDFC Bank share price is ₹30 per share.")
    assert _numeric_tie_out_ok("HDFC Bank trailing P/E is 19.4x", "HDFC Bank trailing P/E of 19.4x was reported.")


def test_duplicate_syndication_from_one_publisher_counts_once():
    docs = [
        _doc("A", "HDFC Bank fraud probe after related-party transaction", "Publisher A", "https://publisher.example.com/a"),
        _doc("B", "HDFC Bank fraud investigation into related-party transaction", "Publisher A", "https://publisher.example.com/b"),
    ]
    accepted, quarantined = evaluate_quorum_graph(docs, [], SimpleNamespace(pe_ratio=None))
    assert not accepted
    assert all(item.quorum_score == 1.0 for item in quarantined)
