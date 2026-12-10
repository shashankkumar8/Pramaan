from __future__ import annotations

import hashlib
import re
import threading
import uuid
from collections import OrderedDict
from pathlib import Path

from fastapi import HTTPException

from portfolio.paper_ledger import PaperLedger

_SESSION_ID_RE = re.compile(r"^[0-9a-fA-F-]{36}$")


def validate_session_id(value: str | None) -> str | None:
    """Return a canonical UUID session id or None; never use raw input in a file path."""
    if not value or not _SESSION_ID_RE.fullmatch(value):
        return None
    try:
        return str(uuid.UUID(value))
    except (ValueError, AttributeError):
        return None


class SessionLedgerStore:
    """Bounded SQLite ledger registry keyed by a one-way hash of a browser UUID."""

    def __init__(self, directory: Path, max_sessions: int = 200):
        self.directory = directory
        self.max_sessions = max(1, max_sessions)
        self._cache: OrderedDict[str, PaperLedger] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, session_id: str | None) -> PaperLedger:
        normalized = validate_session_id(session_id)
        if not normalized:
            raise HTTPException(status_code=400, detail="A valid browser session is required.")
        key = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        self.directory.mkdir(parents=True, exist_ok=True)
        with self._lock:
            ledger = self._cache.pop(key, None)
            if ledger is None:
                ledger = PaperLedger(self.directory / f"{key}.db")
            # Recently used sessions move to the end of the bounded LRU registry.
            self._cache[key] = ledger
            db_file = self.directory / f"{key}.db"
            try:
                db_file.touch(exist_ok=True)
            except OSError:
                pass

            while len(self._cache) > self.max_sessions:
                self._cache.popitem(last=False)

            # Bound persisted demo state as well as the in-memory cache. PaperLedger
            # creates short-lived connections per operation, so old files can be removed.
            db_files = sorted(
                self.directory.glob("*.db"),
                key=lambda path: path.stat().st_mtime,
                reverse=True,
            )
            for stale in db_files[self.max_sessions:]:
                try:
                    stale.unlink(missing_ok=True)
                except OSError:
                    pass
        return ledger
