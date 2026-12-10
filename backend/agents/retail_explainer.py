from __future__ import annotations

import re

from agents.llm_client import call_llm_json
from config import Settings
from models import JudgeVerdict, MarketSnapshot, PortfolioSummary, RetailExplanation

PROHIBITED_PHRASES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bguaranteed\s+returns?\b", re.I), "potential outcomes (not guaranteed)"),
    (re.compile(r"\bsure[-\s]?shot\b", re.I), "probabilistic"),
    (re.compile(r"\bmultibagger\b", re.I), "long-term equity candidate"),
    (re.compile(r"\bbuy\s+immediately\b", re.I), "review educational paper sizing"),
    (re.compile(r"\bstrong\s+buy\b", re.I), "bullish research signal"),
    (re.compile(r"\brisk[-\s]?free\b", re.I), "risk-managed"),
    (re.compile(r"\bexit\s+all\s+positions\b", re.I), "re-evaluate exposure"),
]

EXPLAINER_SYSTEM_PROMPT = """You are a financial-literacy educator operating under an educational-only disclaimer explaining an equity research desk output to a first-time Indian retail investor.
Rules:
- Zero jargon. 5th-grade reading clarity.
- NEVER promise guaranteed returns, multibaggers, or tell the user to buy/sell real money.
- Return strict JSON with keys: english_simple, hindi_devanagari, hinglish, rupee_10k_example."""


def scrub_advisory_language(text: str) -> tuple[str, int]:
    count = 0
    cleaned = text
    for pat, repl in PROHIBITED_PHRASES:
        cleaned, n = pat.subn(repl, cleaned)
        count += n
    return cleaned, count


def _deterministic_explanation(
    snapshot: MarketSnapshot,
    verdict: JudgeVerdict,
    portfolio: PortfolioSummary,
    quarantined_count: int,
) -> RetailExplanation:
    dir_en = (
        "perform better than the broader Nifty 50 index"
        if verdict.direction == "OUTPERFORM_NIFTY"
        else "trail behind the broader Nifty 50 index"
        if verdict.direction == "UNDERPERFORM_NIFTY"
        else "move sideways near the Nifty 50 index"
    )
    dir_hi = (
        "निफ्टी 50 से बेहतर प्रदर्शन करने की"
        if verdict.direction == "OUTPERFORM_NIFTY"
        else "निफ्टी 50 से कमज़ोर रहने की"
        if verdict.direction == "UNDERPERFORM_NIFTY"
        else "निफ्टी 50 के आसपास रहने की"
    )
    dir_hg = (
        "Nifty 50 se behtar perform karne ki"
        if verdict.direction == "OUTPERFORM_NIFTY"
        else "Nifty 50 se kamzor rehne ki"
        if verdict.direction == "UNDERPERFORM_NIFTY"
        else "Nifty 50 ke aas-paas sideways rehne ki"
    )

    q_note_en = (
        f" Our security firewall also blocked {quarantined_count} unverified or manipulated item(s) so rumours could not distort this score."
        if quarantined_count > 0
        else ""
    )

    english_simple = (
        f"{snapshot.company_name} currently trades around ₹{snapshot.current_price:,.2f}. "
        f"Using 2 years of real NSE price history and verified news, our math model estimates a "
        f"{verdict.probability_pct}% chance that this stock could {dir_en} over the next {verdict.horizon_weeks} weeks. "
        f"That still leaves a {100 - verdict.probability_pct}% chance things go the other way, "
        f"so our paper portfolio limits any single stock to 15%.{q_note_en}"
    )

    hindi_devanagari = (
        f"{snapshot.company_name} का शेयर अभी लगभग ₹{snapshot.current_price:,.2f} पर है। "
        f"पिछले 2 वर्षों के एनएसई आंकड़ों और सत्यापित खबरों के आधार पर हमारा मॉडल अगले {verdict.horizon_weeks} हफ्तों में "
        f"{dir_hi} {verdict.probability_pct}% संभावना दिखाता है। "
        f"यह केवल शैक्षिक पेपर-पोर्टफोलियो विश्लेषण है, कोई गारंटी या निवेश सलाह नहीं है। "
        f"जोखिम सीमित रखने के लिए एक ही शेयर में अधिकतम 15% सीमा रखी गई है।"
    )

    hinglish = (
        f"{snapshot.company_name} abhi lagbhag ₹{snapshot.current_price:,.2f} par trade kar raha hai. "
        f"2 saal ke real NSE data aur verified filings check karne ke baad, agle {verdict.horizon_weeks} weeks mein "
        f"is stock ki {dir_hg} {verdict.probability_pct}% probability aa rahi hai. "
        f"Yaad rakhein, {100 - verdict.probability_pct}% chance ulta jaane ka bhi rehta hai, isliye paper portfolio mein "
        f"single-stock limit 15% par lock hai."
    )

    alloc_10k = round(10000.0 * (abs(portfolio.proposed_weight_pct) / 100.0), 0)
    rupee_10k_example = (
        f"On a ₹10,000 learning budget: with 30-day volatility at {snapshot.volatility_30d_pct:.1f}% "
        f"and single-stock exposure hard-capped at 15% (₹1,500 max), the risk engine proposes "
        f"allocating ₹{alloc_10k:,.0f} ({abs(portfolio.proposed_weight_pct):.1f}%) in virtual paper capital "
        f"while holding diversified buffers."
    )

    return RetailExplanation(
        english_simple=english_simple,
        hindi_devanagari=hindi_devanagari,
        hinglish=hinglish,
        rupee_10k_example=rupee_10k_example,
        compliance_rewrites=0,
    )


async def generate_retail_explanation(
    snapshot: MarketSnapshot,
    verdict: JudgeVerdict,
    portfolio: PortfolioSummary,
    quarantined_count: int,
    settings: Settings,
) -> tuple[RetailExplanation, int]:
    fb = _deterministic_explanation(snapshot, verdict, portfolio, quarantined_count)
    user_prompt = (
        f"Stock: {snapshot.company_name} ({snapshot.ticker}), Price: ₹{snapshot.current_price:.2f}\n"
        f"Posterior Forecast: {verdict.direction}, {verdict.probability_pct}% over {verdict.horizon_weeks} weeks.\n"
        f"Proposed Paper Action: {portfolio.proposed_action} ({portfolio.proposed_weight_pct:.1f}%).\n"
        f"Quarantined Threats Blocked: {quarantined_count}.\n"
        "Generate plain-English, Hindi Devanagari, Hinglish, and a ₹10,000 example."
    )

    data, tokens, _ = await call_llm_json(
        settings=settings,
        system_prompt=EXPLAINER_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        use_reasoning_model=False,
        temperature=0.25,
    )

    if data:
        en_raw = str(data.get("english_simple") or fb.english_simple)
        hi_raw = str(data.get("hindi_devanagari") or fb.hindi_devanagari)
        hg_raw = str(data.get("hinglish") or fb.hinglish)
        ex_raw = str(data.get("rupee_10k_example") or fb.rupee_10k_example)
    else:
        en_raw, hi_raw, hg_raw, ex_raw = (
            fb.english_simple,
            fb.hindi_devanagari,
            fb.hinglish,
            fb.rupee_10k_example,
        )

    en, c1 = scrub_advisory_language(en_raw)
    hi, c2 = scrub_advisory_language(hi_raw)
    hg, c3 = scrub_advisory_language(hg_raw)
    ex, c4 = scrub_advisory_language(ex_raw)

    return (
        RetailExplanation(
            english_simple=en,
            hindi_devanagari=hi,
            hinglish=hg,
            rupee_10k_example=ex,
            compliance_rewrites=c1 + c2 + c3 + c4,
        ),
        tokens,
    )
