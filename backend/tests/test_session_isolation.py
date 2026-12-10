from __future__ import annotations

import sys
import uuid
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from session_state import SessionLedgerStore, validate_session_id


def test_browser_sessions_get_distinct_paper_ledgers(tmp_path):
    store = SessionLedgerStore(tmp_path / "sessions")
    first = store.get("11111111-1111-4111-8111-111111111111")
    second = store.get("22222222-2222-4222-8222-222222222222")
    assert first.db_path != second.db_path
    assert first.db_path.exists() and second.db_path.exists()


def test_same_browser_session_reuses_ledger(tmp_path):
    store = SessionLedgerStore(tmp_path / "sessions")
    first = store.get("33333333-3333-4333-8333-333333333333")
    second = store.get("33333333-3333-4333-8333-333333333333")
    assert first is second


def test_session_identifier_is_validated_before_file_path_creation():
    assert validate_session_id("11111111-1111-4111-8111-111111111111")
    assert validate_session_id("not-a-session") is None
    assert validate_session_id("../../etc/passwd") is None


def test_session_ledger_files_are_bounded(tmp_path):
    store = SessionLedgerStore(tmp_path / "sessions", max_sessions=2)
    for _ in range(5):
        store.get(str(uuid.uuid4()))
    assert len(list((tmp_path / "sessions").glob("*.db"))) <= 2
    assert len(store._cache) <= 2
