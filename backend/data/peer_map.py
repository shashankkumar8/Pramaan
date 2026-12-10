from __future__ import annotations

SECTOR_PEER_GROUPS: dict[str, list[str]] = {
    "Financial Services": ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "KOTAKBANK.NS"],
    "Information Technology": ["TCS.NS", "INFY.NS", "HCLTECH.NS", "WIPRO.NS"],
    "Energy & Telecom": ["RELIANCE.NS", "ONGC.NS", "NTPC.NS", "BPCL.NS"],
    "Automobile": ["TATAMOTORS.NS", "MARUTI.NS", "M&M.NS", "BAJAJ-AUTO.NS"],
    "Consumer Defensive": ["ITC.NS", "HINDUNILVR.NS", "NESTLEIND.NS", "BRITANNIA.NS"],
}

TICKER_TO_SECTOR_KEY: dict[str, str] = {
    "HDFCBANK.NS": "Financial Services",
    "ICICIBANK.NS": "Financial Services",
    "SBIN.NS": "Financial Services",
    "KOTAKBANK.NS": "Financial Services",
    "AXISBANK.NS": "Financial Services",
    "TCS.NS": "Information Technology",
    "INFY.NS": "Information Technology",
    "HCLTECH.NS": "Information Technology",
    "WIPRO.NS": "Information Technology",
    "TECHM.NS": "Information Technology",
    "RELIANCE.NS": "Energy & Telecom",
    "ONGC.NS": "Energy & Telecom",
    "NTPC.NS": "Energy & Telecom",
    "BPCL.NS": "Energy & Telecom",
    "TATAMOTORS.NS": "Automobile",
    "MARUTI.NS": "Automobile",
    "M&M.NS": "Automobile",
    "BAJAJ-AUTO.NS": "Automobile",
    "ITC.NS": "Consumer Defensive",
    "HINDUNILVR.NS": "Consumer Defensive",
    "NESTLEIND.NS": "Consumer Defensive",
    "BRITANNIA.NS": "Consumer Defensive",
}

SECTOR_RATE_SHOCK_PCT: dict[str, float] = {
    "Financial Services": -4.2,
    "Automobile": -3.8,
    "Energy & Telecom": -1.8,
    "Information Technology": -0.6,
    "Consumer Defensive": -1.1,
    "Indian Equities": -2.2,
}

RATE_SENSITIVE_SECTORS = {"Financial Services", "Automobile", "Real Estate"}


def get_peers_for_ticker(ticker: str, sector: str = "") -> list[str]:
    key = TICKER_TO_SECTOR_KEY.get(ticker)
    if not key and sector:
        sl = sector.lower()
        if "bank" in sl or "financ" in sl:
            key = "Financial Services"
        elif "tech" in sl or "software" in sl:
            key = "Information Technology"
        elif "auto" in sl:
            key = "Automobile"
        elif "energy" in sl or "oil" in sl or "telecom" in sl:
            key = "Energy & Telecom"
        elif "consumer" in sl or "fmcg" in sl:
            key = "Consumer Defensive"
    peers = list(SECTOR_PEER_GROUPS.get(key or "Financial Services", ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "KOTAKBANK.NS"]))
    filtered = [p for p in peers if p != ticker]
    return filtered[:3]
