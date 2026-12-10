from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from models import MarketSnapshot, PortfolioPosition

VIRTUAL_CAPITAL_INR = 1_000_000.0

SEED_POSITIONS = [
    ("TCS.NS", "Tata Consultancy Services Ltd.", "Information Technology", 28, 4050.0),
    ("ITC.NS", "ITC Ltd.", "Consumer Defensive", 190, 468.0),
]


class PaperLedger:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.execute("PRAGMA busy_timeout = 15000")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS account_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    virtual_capital_inr REAL NOT NULL,
                    cash_inr REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS positions (
                    ticker TEXT PRIMARY KEY,
                    company_name TEXT NOT NULL,
                    sector TEXT NOT NULL,
                    shares INTEGER NOT NULL,
                    avg_price REAL NOT NULL,
                    last_price REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    ticker TEXT NOT NULL,
                    timestamp_ist TEXT NOT NULL,
                    direction TEXT NOT NULL,
                    probability_pct INTEGER NOT NULL,
                    quarantined_count INTEGER NOT NULL,
                    stripped_claims_count INTEGER NOT NULL,
                    payload_json TEXT NOT NULL
                );
                """
            )
            row = conn.execute("SELECT id FROM account_state WHERE id = 1").fetchone()
            if not row:
                self._seed_defaults(conn)

    def _seed_defaults(self, conn: sqlite3.Connection) -> None:
        invested = sum(sh * avg for _, _, _, sh, avg in SEED_POSITIONS)
        cash = round(VIRTUAL_CAPITAL_INR - invested, 2)
        conn.execute(
            "INSERT OR REPLACE INTO account_state (id, virtual_capital_inr, cash_inr) VALUES (1, ?, ?)",
            (VIRTUAL_CAPITAL_INR, cash),
        )
        conn.execute("DELETE FROM positions")
        for ticker, name, sector, shares, avg_price in SEED_POSITIONS:
            conn.execute(
                """
                INSERT INTO positions (ticker, company_name, sector, shares, avg_price, last_price)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (ticker, name, sector, shares, avg_price, avg_price),
            )

    def reset(self) -> None:
        with self._connect() as conn:
            self._seed_defaults(conn)

    def load_state(
        self, active_snapshot: Optional[MarketSnapshot] = None
    ) -> tuple[float, float, list[PortfolioPosition]]:
        with self._connect() as conn:
            acc = conn.execute(
                "SELECT virtual_capital_inr, cash_inr FROM account_state WHERE id = 1"
            ).fetchone()
            virtual_capital = float(acc["virtual_capital_inr"])
            cash_inr = float(acc["cash_inr"])

            rows = conn.execute("SELECT * FROM positions WHERE shares > 0").fetchall()
            positions: list[PortfolioPosition] = []
            for r in rows:
                ticker = r["ticker"]
                curr_price = float(r["last_price"])
                if active_snapshot and active_snapshot.ticker == ticker:
                    curr_price = active_snapshot.current_price
                    conn.execute(
                        "UPDATE positions SET last_price = ? WHERE ticker = ?",
                        (curr_price, ticker),
                    )
                shares = int(r["shares"])
                avg_price = float(r["avg_price"])
                mv = round(shares * curr_price, 2)
                cost = shares * avg_price
                pnl = round(mv - cost, 2)
                pnl_pct = round((pnl / cost) * 100.0, 2) if cost > 0 else 0.0
                positions.append(
                    PortfolioPosition(
                        ticker=ticker,
                        company_name=r["company_name"],
                        sector=r["sector"],
                        shares=shares,
                        avg_price=round(avg_price, 2),
                        current_price=round(curr_price, 2),
                        market_value=mv,
                        weight_pct=0.0,
                        unrealized_pnl_inr=pnl,
                        unrealized_pnl_pct=pnl_pct,
                    )
                )
            return virtual_capital, cash_inr, positions

    def apply_paper_trade(
        self,
        snapshot: MarketSnapshot,
        shares_delta: int,
    ) -> None:
        if shares_delta == 0 or snapshot.current_price <= 0:
            return
        with self._connect() as conn:
            acc = conn.execute(
                "SELECT cash_inr FROM account_state WHERE id = 1"
            ).fetchone()
            cash = float(acc["cash_inr"])
            existing = conn.execute(
                "SELECT shares, avg_price FROM positions WHERE ticker = ?",
                (snapshot.ticker,),
            ).fetchone()

            if shares_delta > 0:
                cost = shares_delta * snapshot.current_price
                if cost > cash:
                    return
                new_cash = round(cash - cost, 2)
                if existing:
                    old_sh = int(existing["shares"])
                    old_avg = float(existing["avg_price"])
                    tot_sh = old_sh + shares_delta
                    new_avg = ((old_sh * old_avg) + cost) / tot_sh
                    conn.execute(
                        "UPDATE positions SET shares = ?, avg_price = ?, last_price = ? WHERE ticker = ?",
                        (tot_sh, new_avg, snapshot.current_price, snapshot.ticker),
                    )
                else:
                    conn.execute(
                        """
                        INSERT INTO positions (ticker, company_name, sector, shares, avg_price, last_price)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            snapshot.ticker,
                            snapshot.company_name,
                            snapshot.sector,
                            shares_delta,
                            snapshot.current_price,
                            snapshot.current_price,
                        ),
                    )
                conn.execute(
                    "UPDATE account_state SET cash_inr = ? WHERE id = 1", (new_cash,)
                )
            else:
                if not existing:
                    return
                sell_sh = min(int(existing["shares"]), abs(shares_delta))
                proceeds = sell_sh * snapshot.current_price
                new_cash = round(cash + proceeds, 2)
                rem_sh = int(existing["shares"]) - sell_sh
                if rem_sh <= 0:
                    conn.execute(
                        "DELETE FROM positions WHERE ticker = ?", (snapshot.ticker,)
                    )
                else:
                    conn.execute(
                        "UPDATE positions SET shares = ?, last_price = ? WHERE ticker = ?",
                        (rem_sh, snapshot.current_price, snapshot.ticker),
                    )
                conn.execute(
                    "UPDATE account_state SET cash_inr = ? WHERE id = 1", (new_cash,)
                )

    def record_audit_log(
        self,
        run_id: str,
        ticker: str,
        timestamp_ist: str,
        direction: str,
        probability_pct: int,
        quarantined_count: int,
        stripped_claims_count: int,
        summary_payload: dict,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (
                    run_id, ticker, timestamp_ist, direction, probability_pct,
                    quarantined_count, stripped_claims_count, payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    ticker,
                    timestamp_ist,
                    direction,
                    probability_pct,
                    quarantined_count,
                    stripped_claims_count,
                    json.dumps(summary_payload),
                ),
            )

    def get_recent_logs(self, limit: int = 10) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT run_id, ticker, timestamp_ist, direction, probability_pct, quarantined_count, stripped_claims_count FROM audit_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
