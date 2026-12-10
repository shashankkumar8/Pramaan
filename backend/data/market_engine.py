from __future__ import annotations

import hashlib
import math
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

import feedparser
import httpx
import numpy as np
import pandas as pd
import yfinance as yf

from data.peer_map import TICKER_TO_SECTOR_KEY, get_peers_for_ticker
from models import (
    DocumentPassage,
    EvidenceDocument,
    MarketSnapshot,
    PeerBenchmark,
    SparklinePoint,
)
from security.verifier import classify_source_tier

IST = timezone(timedelta(hours=5, minutes=30))

SUPPORTED_TICKERS = [
    {"ticker": "HDFCBANK.NS", "name": "HDFC Bank Ltd.", "sector": "Financial Services"},
    {"ticker": "RELIANCE.NS", "name": "Reliance Industries Ltd.", "sector": "Energy & Telecom"},
    {"ticker": "TCS.NS", "name": "Tata Consultancy Services Ltd.", "sector": "Information Technology"},
    {"ticker": "INFY.NS", "name": "Infosys Ltd.", "sector": "Information Technology"},
    {"ticker": "TATAMOTORS.NS", "name": "Tata Motors Ltd.", "sector": "Automobile"},
    {"ticker": "ICICIBANK.NS", "name": "ICICI Bank Ltd.", "sector": "Financial Services"},
    {"ticker": "ITC.NS", "name": "ITC Ltd.", "sector": "Consumer Defensive"},
]

FALLBACK_META: dict[str, dict] = {
    "HDFCBANK.NS": {"name": "HDFC Bank Ltd.", "sector": "Financial Services", "price": 1742.5, "prev_close": 1731.2, "pe": 19.4, "pb": 2.75, "roe": 16.2, "de": 1.12, "mcap_cr": 1324500.0, "beta": 1.08, "vol": 18.4},
    "ICICIBANK.NS": {"name": "ICICI Bank Ltd.", "sector": "Financial Services", "price": 1318.8, "prev_close": 1309.4, "pe": 18.9, "pb": 3.1, "roe": 18.4, "de": 0.98, "mcap_cr": 928600.0, "beta": 1.05, "vol": 19.1},
    "SBIN.NS": {"name": "State Bank of India", "sector": "Financial Services", "price": 824.5, "prev_close": 819.0, "pe": 10.6, "pb": 1.75, "roe": 17.8, "de": 1.35, "mcap_cr": 735800.0, "beta": 1.18, "vol": 23.2},
    "KOTAKBANK.NS": {"name": "Kotak Mahindra Bank Ltd.", "sector": "Financial Services", "price": 1785.0, "prev_close": 1776.0, "pe": 19.2, "pb": 2.6, "roe": 14.5, "de": 0.85, "mcap_cr": 354900.0, "beta": 0.96, "vol": 20.1},
    "RELIANCE.NS": {"name": "Reliance Industries Ltd.", "sector": "Energy & Telecom", "price": 1298.4, "prev_close": 1289.1, "pe": 25.1, "pb": 2.15, "roe": 9.8, "de": 0.44, "mcap_cr": 1756800.0, "beta": 1.12, "vol": 20.6},
    "ONGC.NS": {"name": "Oil & Natural Gas Corp.", "sector": "Energy & Telecom", "price": 262.4, "prev_close": 260.1, "pe": 7.8, "pb": 1.02, "roe": 14.1, "de": 0.39, "mcap_cr": 330100.0, "beta": 1.15, "vol": 26.4},
    "NTPC.NS": {"name": "NTPC Ltd.", "sector": "Energy & Telecom", "price": 368.5, "prev_close": 366.0, "pe": 17.2, "pb": 2.1, "roe": 12.9, "de": 1.38, "mcap_cr": 357300.0, "beta": 0.94, "vol": 22.1},
    "BPCL.NS": {"name": "Bharat Petroleum Corp.", "sector": "Energy & Telecom", "price": 298.2, "prev_close": 295.8, "pe": 8.9, "pb": 1.65, "roe": 21.2, "de": 0.72, "mcap_cr": 129300.0, "beta": 1.08, "vol": 27.8},
    "TCS.NS": {"name": "Tata Consultancy Services Ltd.", "sector": "Information Technology", "price": 4145.0, "prev_close": 4122.5, "pe": 29.8, "pb": 14.2, "roe": 51.4, "de": 0.09, "mcap_cr": 1499200.0, "beta": 0.78, "vol": 17.2},
    "INFY.NS": {"name": "Infosys Ltd.", "sector": "Information Technology", "price": 1892.3, "prev_close": 1879.0, "pe": 27.6, "pb": 8.6, "roe": 31.8, "de": 0.11, "mcap_cr": 785400.0, "beta": 0.85, "vol": 21.3},
    "HCLTECH.NS": {"name": "HCL Technologies Ltd.", "sector": "Information Technology", "price": 1842.0, "prev_close": 1831.0, "pe": 28.4, "pb": 7.4, "roe": 24.5, "de": 0.08, "mcap_cr": 499800.0, "beta": 0.82, "vol": 20.4},
    "WIPRO.NS": {"name": "Wipro Ltd.", "sector": "Information Technology", "price": 298.6, "prev_close": 296.4, "pe": 24.2, "pb": 3.9, "roe": 15.8, "de": 0.21, "mcap_cr": 312400.0, "beta": 0.89, "vol": 22.8},
    "TATAMOTORS.NS": {"name": "Tata Motors Ltd.", "sector": "Automobile", "price": 842.6, "prev_close": 851.2, "pe": 11.4, "pb": 3.2, "roe": 24.5, "de": 0.95, "mcap_cr": 310200.0, "beta": 1.32, "vol": 31.5},
    "MARUTI.NS": {"name": "Maruti Suzuki India Ltd.", "sector": "Automobile", "price": 11680.0, "prev_close": 11610.0, "pe": 25.6, "pb": 4.2, "roe": 16.4, "de": 0.02, "mcap_cr": 367200.0, "beta": 0.78, "vol": 18.6},
    "M&M.NS": {"name": "Mahindra & Mahindra Ltd.", "sector": "Automobile", "price": 3025.0, "prev_close": 2998.0, "pe": 31.2, "pb": 5.3, "roe": 18.2, "de": 1.15, "mcap_cr": 376100.0, "beta": 0.98, "vol": 23.4},
    "BAJAJ-AUTO.NS": {"name": "Bajaj Auto Ltd.", "sector": "Automobile", "price": 9140.0, "prev_close": 9095.0, "pe": 32.8, "pb": 9.1, "roe": 28.4, "de": 0.04, "mcap_cr": 255200.0, "beta": 0.74, "vol": 21.9},
    "ITC.NS": {"name": "ITC Ltd.", "sector": "Consumer Defensive", "price": 478.2, "prev_close": 476.1, "pe": 27.2, "pb": 7.9, "roe": 28.4, "de": 0.01, "mcap_cr": 598100.0, "beta": 0.62, "vol": 14.8},
    "HINDUNILVR.NS": {"name": "Hindustan Unilever Ltd.", "sector": "Consumer Defensive", "price": 2420.0, "prev_close": 2410.0, "pe": 54.8, "pb": 11.2, "roe": 20.4, "de": 0.03, "mcap_cr": 568600.0, "beta": 0.56, "vol": 16.2},
    "NESTLEIND.NS": {"name": "Nestle India Ltd.", "sector": "Consumer Defensive", "price": 2265.0, "prev_close": 2258.0, "pe": 68.4, "pb": 61.2, "roe": 96.5, "de": 0.11, "mcap_cr": 218300.0, "beta": 0.52, "vol": 15.8},
    "BRITANNIA.NS": {"name": "Britannia Industries Ltd.", "sector": "Consumer Defensive", "price": 4910.0, "prev_close": 4892.0, "pe": 53.6, "pb": 29.4, "roe": 55.2, "de": 0.48, "mcap_cr": 118200.0, "beta": 0.58, "vol": 17.4},
}


@dataclass
class RawMarketBundle:
    snapshot: MarketSnapshot
    stock_closes: pd.Series
    nifty_closes: pd.Series
    peer_df: pd.DataFrame
    returns_matrix: pd.DataFrame


_CACHE: dict[str, tuple[float, RawMarketBundle, list[EvidenceDocument]]] = {}
_EXECUTOR = ThreadPoolExecutor(max_workers=4)


def normalize_ticker(raw: str) -> str:
    t = raw.strip().upper()
    if not t:
        return "HDFCBANK.NS"
    if t.startswith("^") or "." in t:
        return t
    return f"{t}.NS"


def _now_ist() -> str:
    return datetime.now(IST).strftime("%d %b %Y, %H:%M IST")


def _compute_rsi_14(closes: np.ndarray) -> float:
    if len(closes) < 15:
        return 50.0
    deltas = np.diff(closes)
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)
    avg_gain = float(np.mean(gains[-14:]))
    avg_loss = float(np.mean(losses[-14:]))
    if avg_loss == 0:
        return 75.0 if avg_gain > 0 else 50.0
    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 2)


def _safe_float(val: object) -> Optional[float]:
    if val is None:
        return None
    try:
        f = float(val)
        if math.isnan(f) or math.isinf(f):
            return None
        return round(f, 2)
    except (TypeError, ValueError):
        return None


def index_passages(texts: list[str]) -> tuple[list[DocumentPassage], str]:
    passages: list[DocumentPassage] = []
    cursor = 0
    joined_parts: list[str] = []
    for idx, t in enumerate(texts, start=1):
        clean = t.strip()
        if not clean:
            continue
        start = cursor
        end = start + len(clean)
        digest = hashlib.sha256(clean.encode("utf-8")).hexdigest()[:16]
        passages.append(
            DocumentPassage(
                passage_id=f"P{idx}",
                text=clean,
                sha256=digest,
                char_start=start,
                char_end=end,
            )
        )
        joined_parts.append(clean)
        cursor = end + 1
    return passages, "\n".join(joined_parts)


def _extract_close_series(df: pd.DataFrame, symbol: str) -> pd.Series:
    if df is None or df.empty:
        return pd.Series(dtype=float)
    if isinstance(df.columns, pd.MultiIndex):
        if symbol in df.columns.get_level_values(0):
            sub = df[symbol]
            if "Close" in sub.columns:
                return sub["Close"].dropna().astype(float)
        return pd.Series(dtype=float)
    if "Close" in df.columns:
        return df["Close"].dropna().astype(float)
    return pd.Series(dtype=float)


def _fetch_live_bundle(ticker: str) -> tuple[RawMarketBundle, list[dict]]:
    peers = get_peers_for_ticker(ticker)
    batch_symbols = list(dict.fromkeys([ticker, "^NSEI", *peers]))

    dl = yf.download(
        tickers=batch_symbols,
        period="2y",
        interval="1d",
        group_by="ticker",
        auto_adjust=True,
        threads=True,
        progress=False,
    )

    stock_closes = _extract_close_series(dl, ticker)
    nifty_closes = _extract_close_series(dl, "^NSEI")

    if stock_closes.empty or len(stock_closes) < 25:
        raise ValueError(f"Insufficient live 2Y history for {ticker}")

    # Extract OHLC for target
    if isinstance(dl.columns, pd.MultiIndex) and ticker in dl.columns.get_level_values(0):
        target_df = dl[ticker].dropna(subset=["Close"])
    else:
        target_df = dl.dropna(subset=["Close"])

    highs = target_df["High"].dropna().to_numpy(dtype=float) if "High" in target_df.columns else stock_closes.to_numpy()
    lows = target_df["Low"].dropna().to_numpy(dtype=float) if "Low" in target_df.columns else stock_closes.to_numpy()

    # Fetch live info for target (bounded)
    stock_obj = yf.Ticker(ticker)
    info: dict = {}
    try:
        info = stock_obj.info or {}
    except Exception:
        info = {}

    closes_arr = stock_closes.to_numpy(dtype=float)
    current_price = round(float(closes_arr[-1]), 2)
    prev_close = round(float(closes_arr[-2]) if len(closes_arr) >= 2 else current_price, 2)
    change_pct = round(((current_price - prev_close) / prev_close) * 100.0, 2) if prev_close else 0.0

    returns = np.diff(closes_arr) / closes_arr[:-1]
    vol_30d = round(float(np.std(returns[-30:], ddof=1) * math.sqrt(252) * 100.0), 2) if len(returns) >= 15 else 20.0

    nifty_arr = nifty_closes.to_numpy(dtype=float) if not nifty_closes.empty else np.array([])
    nifty_price = round(float(nifty_arr[-1]), 2) if len(nifty_arr) else 24250.0
    nifty_prev = round(float(nifty_arr[-2]), 2) if len(nifty_arr) >= 2 else nifty_price
    nifty_change_pct = round(((nifty_price - nifty_prev) / nifty_prev) * 100.0, 2) if nifty_prev else 0.0

    beta = 1.0
    if not nifty_closes.empty:
        joined = pd.DataFrame({"stock": stock_closes.tail(252), "nifty": nifty_closes.tail(252)}).dropna()
        if len(joined) >= 20:
            s_ret = joined["stock"].pct_change().dropna().to_numpy()
            n_ret = joined["nifty"].pct_change().dropna().to_numpy()
            var_n = float(np.var(n_ret, ddof=1))
            if var_n > 0:
                cov = float(np.cov(s_ret, n_ret, ddof=1)[0, 1])
                beta = round(max(0.2, min(2.5, cov / var_n)), 2)

    recent_1y = closes_arr[-252:] if len(closes_arr) >= 252 else closes_arr
    cummax = np.maximum.accumulate(recent_1y)
    drawdowns = (recent_1y / cummax) - 1.0
    max_dd_pct = round(float(np.min(drawdowns) * 100.0), 2)

    rsi_14 = _compute_rsi_14(closes_arr)
    sma_50 = round(float(np.mean(closes_arr[-50:])) if len(closes_arr) >= 50 else float(np.mean(closes_arr)), 2)
    sma_200 = round(float(np.mean(closes_arr[-200:])) if len(closes_arr) >= 200 else float(np.mean(closes_arr)), 2)

    def _ret(n: int) -> float:
        if len(closes_arr) > n and closes_arr[-n - 1] > 0:
            return round(((closes_arr[-1] / closes_arr[-n - 1]) - 1.0) * 100.0, 2)
        return 0.0

    # 1Y relative performance vs Nifty 50 (indexed to 100) for Recharts
    rel_df = pd.DataFrame({"stock": stock_closes.tail(252), "nifty": nifty_closes.tail(252)}).dropna()
    if len(rel_df) > 65:
        # Downsample cleanly every 3 trading days (~80 points) for crisp charting
        sampled = rel_df.iloc[::3]
        if rel_df.index[-1] != sampled.index[-1]:
            sampled = pd.concat([sampled, rel_df.iloc[[-1]]])
    else:
        sampled = rel_df

    base_s = float(sampled["stock"].iloc[0]) if not sampled.empty else current_price
    base_n = float(sampled["nifty"].iloc[0]) if not sampled.empty else nifty_price
    sparkline = [
        SparklinePoint(
            date=idx.strftime("%d %b"),
            close=round(float(row["stock"]), 2),
            stock_indexed=round((float(row["stock"]) / base_s) * 100.0, 2),
            nifty_indexed=round((float(row["nifty"]) / base_n) * 100.0, 2),
            benchmark_close=round(float(row["nifty"]), 2),
        )
        for idx, row in sampled.iterrows()
    ]

    meta_fb = FALLBACK_META.get(ticker, {})
    company_name = str(info.get("longName") or info.get("shortName") or meta_fb.get("name") or ticker)
    sector = str(TICKER_TO_SECTOR_KEY.get(ticker) or info.get("sector") or meta_fb.get("sector") or "Indian Equities")
    mcap_raw = info.get("marketCap")
    market_cap_cr = round(float(mcap_raw) / 1e7, 1) if mcap_raw else meta_fb.get("mcap_cr")
    pe_ratio = _safe_float(info.get("trailingPE")) or meta_fb.get("pe")
    pb_ratio = _safe_float(info.get("priceToBook")) or meta_fb.get("pb")
    roe_raw = info.get("returnOnEquity")
    roe_pct = round(float(roe_raw) * 100.0, 2) if roe_raw is not None else meta_fb.get("roe")
    de_raw = info.get("debtToEquity")
    debt_to_equity = round(float(de_raw) / 100.0, 2) if de_raw is not None else meta_fb.get("de")

    # Build Peer Benchmarks
    peer_rows: list[PeerBenchmark] = [
        PeerBenchmark(
            ticker=ticker,
            name=company_name,
            current_price=current_price,
            pe_ratio=pe_ratio,
            pb_ratio=pb_ratio,
            roe_pct=roe_pct,
            return_3m_pct=_ret(63),
            is_target=True,
        )
    ]
    peer_series_map: dict[str, pd.Series] = {ticker: stock_closes}
    if not nifty_closes.empty:
        peer_series_map["^NSEI"] = nifty_closes

    for pt in peers:
        p_close = _extract_close_series(dl, pt)
        p_fb = FALLBACK_META.get(pt, {})
        if not p_close.empty and len(p_close) > 5:
            p_arr = p_close.to_numpy(dtype=float)
            p_curr = round(float(p_arr[-1]), 2)
            p_ret3m = round(((p_arr[-1] / p_arr[-64]) - 1.0) * 100.0, 2) if len(p_arr) > 64 else 0.0
            peer_series_map[pt] = p_close
        else:
            p_curr = float(p_fb.get("price", 1000.0))
            p_ret3m = 2.5
        peer_rows.append(
            PeerBenchmark(
                ticker=pt,
                name=str(p_fb.get("name", pt)),
                current_price=p_curr,
                pe_ratio=p_fb.get("pe"),
                pb_ratio=p_fb.get("pb"),
                roe_pct=p_fb.get("roe"),
                return_3m_pct=p_ret3m,
                is_target=False,
            )
        )

    returns_df = pd.DataFrame(peer_series_map).tail(252).pct_change().dropna()
    peer_df = pd.DataFrame([p.model_dump() for p in peer_rows])

    yf_news: list[dict] = []
    try:
        raw_news = getattr(stock_obj, "news", None) or []
        for item in raw_news[:4]:
            content = item.get("content") if isinstance(item.get("content"), dict) else item
            title = content.get("title") or ""
            pub = (
                (content.get("provider") or {}).get("displayName")
                if isinstance(content.get("provider"), dict)
                else content.get("publisher")
            ) or "Yahoo Finance"
            summary = content.get("summary") or content.get("description") or title
            url = (
                (content.get("canonicalUrl") or {}).get("url")
                if isinstance(content.get("canonicalUrl"), dict)
                else content.get("link")
            )
            if title:
                yf_news.append({"title": title, "source": pub, "summary": summary, "url": url})
    except Exception:
        yf_news = []

    snapshot = MarketSnapshot(
        ticker=ticker,
        company_name=company_name,
        sector=sector,
        currency="INR",
        current_price=current_price,
        previous_close=prev_close,
        change_pct=change_pct,
        day_high=round(float(highs[-1]), 2),
        day_low=round(float(lows[-1]), 2),
        week_52_high=round(float(np.max(recent_1y)), 2),
        week_52_low=round(float(np.min(recent_1y)), 2),
        market_cap_cr=market_cap_cr,
        pe_ratio=pe_ratio,
        pb_ratio=pb_ratio,
        roe_pct=roe_pct,
        debt_to_equity=debt_to_equity,
        volatility_30d_pct=vol_30d,
        beta_vs_nifty=beta,
        max_drawdown_1y_pct=max_dd_pct,
        rsi_14=rsi_14,
        sma_50=sma_50,
        sma_200=sma_200,
        return_1m_pct=_ret(21),
        return_3m_pct=_ret(63),
        return_1y_pct=_ret(250),
        nifty_price=nifty_price,
        nifty_change_pct=nifty_change_pct,
        freshness="LIVE",
        fetched_at_ist=_now_ist(),
        data_source="yfinance (2Y .NS + ^NSEI + 3 NSE Peers)",
        peers=peer_rows,
        sparkline=sparkline,
    )
    return (
        RawMarketBundle(
            snapshot=snapshot,
            stock_closes=stock_closes,
            nifty_closes=nifty_closes,
            peer_df=peer_df,
            returns_matrix=returns_df,
        ),
        yf_news,
    )


def _fetch_rss_headlines(company_name: str, ticker: str) -> list[dict]:
    clean_query = company_name.split(" Ltd")[0].replace(" ", "+")
    short_sym = ticker.replace(".NS", "")
    rss_urls = [
        (
            f"https://news.google.com/rss/search?q={clean_query}+NSE+stock&hl=en-IN&gl=IN&ceid=IN:en",
            "Economic Times / Financial Press RSS",
        ),
        (
            "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
            "Economic Times Markets RSS",
        ),
    ]
    items: list[dict] = []
    with httpx.Client(timeout=3.5, follow_redirects=True) as client:
        for url, default_source in rss_urls:
            try:
                resp = client.get(url, headers={"User-Agent": "PramaanResearchDesk/2.0"})
                if resp.status_code != 200:
                    continue
                feed = feedparser.parse(resp.text)
                for entry in feed.entries[:4]:
                    title = getattr(entry, "title", "").strip()
                    if not title:
                        continue
                    source_name = default_source
                    if " - " in title:
                        parts = title.rsplit(" - ", 1)
                        if len(parts[1]) < 45:
                            title, source_name = parts[0].strip(), parts[1].strip()
                    if (
                        short_sym.lower() in title.lower()
                        or clean_query.split("+")[0].lower() in title.lower()
                        or "nifty" in title.lower()
                        or "rbi" in title.lower()
                        or len(items) < 2
                    ):
                        summary = getattr(entry, "summary", "") or title
                        summary = pd.Series([summary]).str.replace(r"<[^>]+>", " ", regex=True).iloc[0]
                        items.append(
                            {
                                "title": title,
                                "source": source_name,
                                "summary": " ".join(summary.split())[:360] or title,
                                "url": getattr(entry, "link", None),
                            }
                        )
                    if len(items) >= 4:
                        return items
            except Exception:
                continue
    return items


def _build_fallback_bundle(ticker: str) -> RawMarketBundle:
    meta = FALLBACK_META.get(
        ticker,
        {"name": ticker.replace(".NS", " India Ltd."), "sector": "Indian Equities", "price": 1250.0, "prev_close": 1242.0, "pe": 22.5, "pb": 3.1, "roe": 15.0, "de": 0.45, "mcap_cr": 250000.0, "beta": 1.0, "vol": 21.0},
    )
    p = float(meta["price"])
    prev = float(meta["prev_close"])
    chg = round(((p - prev) / prev) * 100.0, 2)

    rng_dates = pd.bdate_range(end=datetime.now(), periods=504)
    seed_val = sum(ord(c) for c in ticker)
    gen = np.random.default_rng(seed_val)
    n_ret = gen.normal(0.0004, 0.0085, len(rng_dates))
    s_ret = meta["beta"] * n_ret + gen.normal(0.00015, 0.009, len(rng_dates))
    nifty_series = pd.Series(22000.0 * np.cumprod(1.0 + n_ret), index=rng_dates)
    stock_series = pd.Series((p * 0.88) * np.cumprod(1.0 + s_ret), index=rng_dates)
    stock_series.iloc[-1] = p
    stock_series.iloc[-2] = prev

    rel = pd.DataFrame({"stock": stock_series.tail(252), "nifty": nifty_series.tail(252)}).iloc[::3]
    b_s, b_n = float(rel["stock"].iloc[0]), float(rel["nifty"].iloc[0])
    sparkline = [
        SparklinePoint(
            date=idx.strftime("%d %b"),
            close=round(float(row["stock"]), 2),
            stock_indexed=round((float(row["stock"]) / b_s) * 100.0, 2),
            nifty_indexed=round((float(row["nifty"]) / b_n) * 100.0, 2),
            benchmark_close=round(float(row["nifty"]), 2),
        )
        for idx, row in rel.iterrows()
    ]

    peers = get_peers_for_ticker(ticker, meta["sector"])
    peer_rows = [
        PeerBenchmark(
            ticker=ticker,
            name=meta["name"],
            current_price=p,
            pe_ratio=meta["pe"],
            pb_ratio=meta["pb"],
            roe_pct=meta["roe"],
            return_3m_pct=4.8,
            is_target=True,
        )
    ]
    for pt in peers:
        pf = FALLBACK_META.get(pt, {})
        peer_rows.append(
            PeerBenchmark(
                ticker=pt,
                name=str(pf.get("name", pt)),
                current_price=float(pf.get("price", 1000.0)),
                pe_ratio=pf.get("pe", 20.0),
                pb_ratio=pf.get("pb", 3.0),
                roe_pct=pf.get("roe", 15.0),
                return_3m_pct=3.1,
                is_target=False,
            )
        )

    snapshot = MarketSnapshot(
        ticker=ticker,
        company_name=meta["name"],
        sector=meta["sector"],
        currency="INR",
        current_price=p,
        previous_close=prev,
        change_pct=chg,
        day_high=round(p * 1.012, 2),
        day_low=round(p * 0.988, 2),
        week_52_high=round(float(stock_series.tail(252).max()), 2),
        week_52_low=round(float(stock_series.tail(252).min()), 2),
        market_cap_cr=meta["mcap_cr"],
        pe_ratio=meta["pe"],
        pb_ratio=meta["pb"],
        roe_pct=meta["roe"],
        debt_to_equity=meta["de"],
        volatility_30d_pct=meta["vol"],
        beta_vs_nifty=meta["beta"],
        max_drawdown_1y_pct=-11.4,
        rsi_14=54.2,
        sma_50=round(float(stock_series.tail(50).mean()), 2),
        sma_200=round(float(stock_series.tail(200).mean()), 2),
        return_1m_pct=round(float(stock_series.iloc[-1] / stock_series.iloc[-22] - 1) * 100.0, 2),
        return_3m_pct=round(float(stock_series.iloc[-1] / stock_series.iloc[-64] - 1) * 100.0, 2),
        return_1y_pct=round(float(stock_series.iloc[-1] / stock_series.iloc[-253] - 1) * 100.0, 2),
        nifty_price=round(float(nifty_series.iloc[-1]), 2),
        nifty_change_pct=round(float(nifty_series.iloc[-1] / nifty_series.iloc[-2] - 1) * 100.0, 2),
        freshness="SYNTHETIC",
        fetched_at_ist=_now_ist(),
        data_source="SYNTHETIC DEMO DATA - simulated random-walk prices and illustrative fundamentals (live feed unavailable). NOT real market data.",
        peers=peer_rows,
        sparkline=sparkline,
    )
    ret_df = pd.DataFrame({ticker: stock_series, "^NSEI": nifty_series}).tail(252).pct_change().dropna()
    return RawMarketBundle(
        snapshot=snapshot,
        stock_closes=stock_series,
        nifty_closes=nifty_series,
        peer_df=pd.DataFrame([pr.model_dump() for pr in peer_rows]),
        returns_matrix=ret_df,
    )


def _snapshot_to_evidence_docs(
    snapshot: MarketSnapshot, news_items: list[dict]
) -> list[EvidenceDocument]:
    docs: list[EvidenceDocument] = []
    now_str = snapshot.fetched_at_ist

    p1 = (
        f"{snapshot.company_name} ({snapshot.ticker}) trades at ₹{snapshot.current_price:.2f} "
        f"({snapshot.change_pct:+.2f}% daily change) versus Nifty 50 at {snapshot.nifty_price:.2f} "
        f"({snapshot.nifty_change_pct:+.2f}%). 52-week range is ₹{snapshot.week_52_low:.2f} to ₹{snapshot.week_52_high:.2f}."
    )
    p2 = (
        f"Deterministic technical indicators: 1M return {snapshot.return_1m_pct:+.2f}%, "
        f"3M return {snapshot.return_3m_pct:+.2f}%, 1Y return {snapshot.return_1y_pct:+.2f}%. "
        f"Price vs 50-DMA (₹{snapshot.sma_50:.2f}) and 200-DMA (₹{snapshot.sma_200:.2f}); "
        f"14-day RSI stands at {snapshot.rsi_14:.1f}."
    )
    p3 = (
        f"Risk & Valuation profile: 30-day annualized volatility is {snapshot.volatility_30d_pct:.2f}%, "
        f"beta against Nifty 50 is {snapshot.beta_vs_nifty:.2f}, and 1Y max drawdown is {snapshot.max_drawdown_1y_pct:.2f}%. "
        f"Trailing P/E is {snapshot.pe_ratio if snapshot.pe_ratio is not None else 'N/A'}x, "
        f"P/B is {snapshot.pb_ratio if snapshot.pb_ratio is not None else 'N/A'}x, "
        f"ROE is {snapshot.roe_pct if snapshot.roe_pct is not None else 'N/A'}%, "
        f"and Debt-to-Equity is {snapshot.debt_to_equity if snapshot.debt_to_equity is not None else 'N/A'}."
    )
    mkt_passages, mkt_raw = index_passages([p1, p2, p3])
    docs.append(
        EvidenceDocument(
            doc_id="MKT-01",
            title=f"Quantitative NSE Market & Financial Ledger ({snapshot.ticker})",
            source=snapshot.data_source,
            source_tier="TIER_2" if snapshot.freshness != "SYNTHETIC" else "TIER_3",
            event_category="EARNINGS",
            published_at=now_str,
            quorum_score=2.0,
            required_quorum=1.0,
            passages=mkt_passages,
            raw_text=mkt_raw,
        )
    )

    mac1 = (
        f"{snapshot.company_name} operates in the {snapshot.sector} sector alongside NSE peers "
        f"{', '.join(p.ticker for p in snapshot.peers if not p.is_target)}. "
        f"Financial Services and Automobile equities exhibit elevated sensitivity to RBI repo rate cycles and domestic credit spreads."
    )
    mac2 = (
        f"With a realized beta of {snapshot.beta_vs_nifty:.2f} relative to Nifty 50 and 30D volatility of {snapshot.volatility_30d_pct:.2f}%, "
        f"a 10% Nifty 50 index shock implies an estimated {round(snapshot.beta_vs_nifty * 10, 1)}% directional move before idiosyncratic catalysts."
    )
    mac_passages, mac_raw = index_passages([mac1, mac2])
    docs.append(
        EvidenceDocument(
            doc_id="MAC-01",
            title=f"NSE Peer Benchmarking & Macro Sensitivity ({snapshot.sector})",
            source="Pramaan-derived sector and macro sensitivity context (not an external source)",
            source_tier="TIER_3",
            event_category="MACRO_POLICY",
            published_at=now_str,
            quorum_score=2.0,
            required_quorum=1.0,
            passages=mac_passages,
            raw_text=mac_raw,
        )
    )

    for idx, item in enumerate(news_items[:4], start=1):
        doc_id = f"NEWS-0{idx}"
        tier = classify_source_tier(item.get("source", ""), item.get("title", ""), item.get("url"))
        body = item.get("summary") or item.get("title") or ""
        n_passages, n_raw = index_passages([body])
        docs.append(
            EvidenceDocument(
                doc_id=doc_id,
                title=item["title"],
                source=item["source"],
                source_tier=tier,
                event_category="GENERAL",
                published_at=now_str,
                url=item.get("url"),
                quorum_score=2.0 if tier == "TIER_1" else 1.0 if tier == "TIER_2" else 0.25,
                required_quorum=1.0,
                passages=n_passages,
                raw_text=n_raw,
            )
        )

    return docs


def get_market_bundle_and_evidence(
    raw_ticker: str, ttl_seconds: int = 300
) -> tuple[RawMarketBundle, list[EvidenceDocument]]:
    ticker = normalize_ticker(raw_ticker)
    now_ts = time.time()

    cached = _CACHE.get(ticker)
    if cached and (now_ts - cached[0]) < ttl_seconds:
        bundle, docs = cached[1], cached[2]
        return bundle, [d.model_copy(deep=True) for d in docs]

    try:
        future = _EXECUTOR.submit(_fetch_live_bundle, ticker)
        bundle, yf_news = future.result(timeout=14.0)
        rss_news = _fetch_rss_headlines(bundle.snapshot.company_name, ticker)
        combined_news = (yf_news + rss_news)[:4]
        docs = _snapshot_to_evidence_docs(bundle.snapshot, combined_news)
        _CACHE[ticker] = (now_ts, bundle, docs)
        return bundle, [d.model_copy(deep=True) for d in docs]
    except (FuturesTimeoutError, Exception):
        if cached:
            bundle, docs = cached[1], cached[2]
            snap_cached = bundle.snapshot.model_copy(update={"freshness": "CACHED"})
            return (
                RawMarketBundle(
                    snapshot=snap_cached,
                    stock_closes=bundle.stock_closes,
                    nifty_closes=bundle.nifty_closes,
                    peer_df=bundle.peer_df,
                    returns_matrix=bundle.returns_matrix,
                ),
                [d.model_copy(deep=True) for d in docs],
            )
        bundle = _build_fallback_bundle(ticker)
        rss_news = _fetch_rss_headlines(bundle.snapshot.company_name, ticker)
        docs = _snapshot_to_evidence_docs(bundle.snapshot, rss_news)
        _CACHE[ticker] = (now_ts, bundle, docs)
        return bundle, [d.model_copy(deep=True) for d in docs]
