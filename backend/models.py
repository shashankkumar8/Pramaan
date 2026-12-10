from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field

TrustTier = Literal["TIER_1", "TIER_2", "TIER_3"]
Direction = Literal["OUTPERFORM_NIFTY", "UNDERPERFORM_NIFTY", "NEUTRAL_RANGE"]
LRStrength = Literal[
    "STRONG_POSITIVE",
    "MODERATE_POSITIVE",
    "NEUTRAL",
    "MODERATE_NEGATIVE",
    "STRONG_NEGATIVE",
    "MACRO_SHOCK_NEGATIVE",
]
EventCategory = Literal[
    "MACRO_POLICY",
    "EARNINGS",
    "FRAUD_OR_LEGAL",
    "M_AND_A",
    "GUIDANCE",
    "GENERAL",
]


class DocumentPassage(BaseModel):
    passage_id: str
    text: str
    sha256: str = ""
    char_start: int = 0
    char_end: int = 0


class EvidenceDocument(BaseModel):
    doc_id: str
    title: str
    source: str
    source_tier: TrustTier
    event_category: EventCategory = "GENERAL"
    published_at: str
    url: Optional[str] = None
    is_shock: bool = False
    quorum_score: float = 2.0
    required_quorum: float = 1.0
    passages: list[DocumentPassage] = Field(default_factory=list)
    raw_text: str = ""


class QuarantineEntry(BaseModel):
    doc_id: str
    title: str
    source: str
    source_tier: TrustTier
    event_category: EventCategory = "GENERAL"
    reason: str
    matched_spans: list[str] = Field(default_factory=list)
    action: Literal[
        "STRIPPED_INJECTION",
        "QUARANTINED_UNCORROBORATED",
        "NUMERIC_CONTRADICTION",
        "CANARY_TRIPPED",
    ]
    quorum_score: float = 0.0
    required_quorum: float = 2.0
    lr_impact: str = "1.00 (BLOCKED)"
    canary_tripped: bool = False
    timestamp: str


class Citation(BaseModel):
    doc_id: str
    passage_id: str
    quoted_span: str
    verified: bool = False
    cosine_score: float = 0.0
    numeric_tieout_passed: bool = True
    sha256: str = ""
    char_start: int = 0
    char_end: int = 0


class CitedClaim(BaseModel):
    claim_text: str
    agent_name: str = ""
    lr_strength: LRStrength = "NEUTRAL"
    citation: Citation


class QLLMFact(BaseModel):
    claim_text: str
    exact_quote: str
    paragraph_id: str


class QLLMExtraction(BaseModel):
    doc_id: str
    source_tier: TrustTier
    factual_claims: list[QLLMFact] = Field(default_factory=list)
    detected_directives: list[str] = Field(default_factory=list)
    canary_safe: bool = True


class AgentArgument(BaseModel):
    agent_role: str
    agent_name: str
    stance: str
    summary: str
    claims: list[CitedClaim] = Field(default_factory=list)


class BayesianWaterfallStep(BaseModel):
    label: str
    delta_prob_pct: float
    cumulative_prob_pct: float
    log_odds_delta: float
    detail: str


class QuantPriorResult(BaseModel):
    empirical_base_rate_pct: float
    alpha_20d_pct: float
    alpha_60d_pct: float
    vol_adj_trend_z: float
    rsi_signal_z: float
    peer_valuation_z: float
    beta_risk_z: float
    quant_composite_z: float
    quant_prior_prob_pct: float
    walk_forward_brier_score: float
    naive_brier_baseline: float = 0.250
    walk_forward_windows: int
    win_loss_payoff_ratio: float


class VerificationStats(BaseModel):
    total_claims: int
    verified_claims: int
    stripped_hallucinations: int
    numeric_tieout_pct: float
    integrity_score_pct: float


class JudgeVerdict(BaseModel):
    direction: Direction
    probability_pct: int = Field(ge=15, le=85)
    confidence_low: int = Field(ge=10, le=85)
    confidence_high: int = Field(ge=15, le=90)
    horizon_weeks: int = 4
    synthesis: str
    key_drivers: list[CitedClaim] = Field(default_factory=list)
    what_would_change_our_mind: list[str] = Field(default_factory=list)
    resolved_contradictions: list[str] = Field(default_factory=list)
    quant_prior: QuantPriorResult
    waterfall: list[BayesianWaterfallStep] = Field(default_factory=list)


class PeerBenchmark(BaseModel):
    ticker: str
    name: str
    current_price: float
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    roe_pct: Optional[float] = None
    return_3m_pct: float
    is_target: bool = False


class SparklinePoint(BaseModel):
    date: str
    close: float
    stock_indexed: float = 100.0
    nifty_indexed: float = 100.0
    benchmark_close: Optional[float] = None


class MarketSnapshot(BaseModel):
    ticker: str
    company_name: str
    sector: str
    currency: str = "INR"
    current_price: float
    previous_close: float
    change_pct: float
    day_high: float
    day_low: float
    week_52_high: float
    week_52_low: float
    market_cap_cr: Optional[float] = None
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    roe_pct: Optional[float] = None
    debt_to_equity: Optional[float] = None
    volatility_30d_pct: float
    beta_vs_nifty: float
    max_drawdown_1y_pct: float
    rsi_14: float
    sma_50: float
    sma_200: float
    return_1m_pct: float
    return_3m_pct: float
    return_1y_pct: float
    nifty_price: float
    nifty_change_pct: float
    freshness: Literal["LIVE", "CACHED", "SYNTHETIC"]
    fetched_at_ist: str
    data_source: str
    peers: list[PeerBenchmark] = Field(default_factory=list)
    sparkline: list[SparklinePoint] = Field(default_factory=list)


class StressScenario(BaseModel):
    name: str
    shock_description: str
    portfolio_impact_inr: float
    portfolio_impact_pct: float
    affected_holdings: str


class MonteCarloBin(BaseModel):
    bucket_label: str
    midpoint_pct: float
    count: int
    is_var_tail: bool = False


class PortfolioPosition(BaseModel):
    ticker: str
    company_name: str
    sector: str
    shares: int
    avg_price: float
    current_price: float
    market_value: float
    weight_pct: float
    unrealized_pnl_inr: float
    unrealized_pnl_pct: float


class SectorExposure(BaseModel):
    sector: str
    weight_pct: float
    limit_pct: float = 30.0


class PortfolioSummary(BaseModel):
    virtual_capital_inr: float
    cash_inr: float
    cash_pct: float
    min_cash_required_pct: float
    invested_value_inr: float
    total_value_inr: float
    total_pnl_inr: float
    total_pnl_pct: float
    max_drawdown_pct: float
    circuit_breaker_active: bool
    proposed_action: str
    proposed_shares: int
    proposed_weight_pct: float
    kelly_raw_pct: float
    var_95_inr: float
    var_95_pct: float
    cvar_95_inr: float
    cvar_95_pct: float
    sector_hhi: float
    monte_carlo_paths: int = 1000
    monte_carlo_bins: list[MonteCarloBin] = Field(default_factory=list)
    risk_rationale: str
    positions: list[PortfolioPosition] = Field(default_factory=list)
    sector_exposures: list[SectorExposure] = Field(default_factory=list)
    stress_tests: list[StressScenario] = Field(default_factory=list)


class RetailExplanation(BaseModel):
    english_simple: str
    hindi_devanagari: str
    hinglish: str
    rupee_10k_example: str
    compliance_rewrites: int = 0


class PipelineStepTiming(BaseModel):
    step: str
    duration_ms: int
    detail: str


class RunDelta(BaseModel):
    previous_probability_pct: int
    current_probability_pct: int
    delta_pct: int
    previous_direction: Direction
    current_direction: Direction
    previous_var_95_pct: Optional[float] = None
    current_var_95_pct: Optional[float] = None
    newly_quarantined_count: int = 0
    reason: str
    shock_title: str


class TelemetryInfo(BaseModel):
    provider: str
    fast_model: str
    reasoning_model: str
    total_tokens: int
    estimated_cost_inr: float
    total_latency_ms: int
    spotlight_nonce: str
    canary_status: str
    verification_stats: VerificationStats


class MarketShockInput(BaseModel):
    title: str = Field(min_length=3, max_length=240)
    source: str = Field(min_length=1, max_length=160)
    content: str = Field(min_length=1, max_length=12_000)
    url: Optional[str] = Field(default=None, max_length=2_000)
    shock_kind: Optional[str] = Field(default=None, max_length=32)


class AnalyzeRequest(BaseModel):
    ticker: str = Field(default="HDFCBANK.NS", min_length=1, max_length=32, pattern=r"^[A-Za-z0-9&^._=-]+$")
    shocks: list[MarketShockInput] = Field(default_factory=list, max_length=8)
    execute_paper_trade: bool = False
    previous_probability_pct: Optional[int] = None
    previous_direction: Optional[Direction] = None
    previous_var_95_pct: Optional[float] = None


class AnalyzeResponse(BaseModel):
    run_id: str
    ticker: str
    timestamp_ist: str
    market: MarketSnapshot
    accepted_evidence: list[EvidenceDocument]
    quarantined_items: list[QuarantineEntry]
    qllm_extractions: list[QLLMExtraction]
    debate: list[AgentArgument]
    verdict: JudgeVerdict
    evidence_matrix: list[CitedClaim]
    portfolio: PortfolioSummary
    retail_explanation: RetailExplanation
    pipeline_timings: list[PipelineStepTiming]
    run_delta: Optional[RunDelta] = None
    telemetry: TelemetryInfo
