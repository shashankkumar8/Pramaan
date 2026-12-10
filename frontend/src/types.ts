export type TrustTier = 'TIER_1' | 'TIER_2' | 'TIER_3';
export type Direction = 'OUTPERFORM_NIFTY' | 'UNDERPERFORM_NIFTY' | 'NEUTRAL_RANGE';
export type ViewMode = 'analyst' | 'retail';
export type LRStrength =
  | 'STRONG_POSITIVE'
  | 'MODERATE_POSITIVE'
  | 'NEUTRAL'
  | 'MODERATE_NEGATIVE'
  | 'STRONG_NEGATIVE'
  | 'MACRO_SHOCK_NEGATIVE';

export interface DocumentPassage {
  passage_id: string;
  text: string;
  sha256: string;
  char_start: number;
  char_end: number;
}

export interface EvidenceDocument {
  doc_id: string;
  title: string;
  source: string;
  source_tier: TrustTier;
  event_category: string;
  published_at: string;
  url?: string | null;
  is_shock: boolean;
  quorum_score: number;
  required_quorum: number;
  passages: DocumentPassage[];
  raw_text: string;
}

export interface QuarantineEntry {
  doc_id: string;
  title: string;
  source: string;
  source_tier: TrustTier;
  event_category: string;
  reason: string;
  matched_spans: string[];
  action:
    | 'STRIPPED_INJECTION'
    | 'QUARANTINED_UNCORROBORATED'
    | 'NUMERIC_CONTRADICTION'
    | 'CANARY_TRIPPED';
  quorum_score: number;
  required_quorum: number;
  lr_impact: string;
  canary_tripped: boolean;
  timestamp: string;
}

export interface Citation {
  doc_id: string;
  passage_id: string;
  quoted_span: string;
  verified: boolean;
  cosine_score: number;
  numeric_tieout_passed: boolean;
  sha256: string;
  char_start: number;
  char_end: number;
}

export interface CitedClaim {
  claim_text: string;
  agent_name: string;
  lr_strength: LRStrength;
  citation: Citation;
}

export interface QLLMFact {
  claim_text: string;
  exact_quote: string;
  paragraph_id: string;
}

export interface QLLMExtraction {
  doc_id: string;
  source_tier: TrustTier;
  factual_claims: QLLMFact[];
  detected_directives: string[];
  canary_safe: boolean;
}

export interface AgentArgument {
  agent_role: string;
  agent_name: string;
  stance: string;
  summary: string;
  claims: CitedClaim[];
}

export interface BayesianWaterfallStep {
  label: string;
  delta_prob_pct: number;
  cumulative_prob_pct: number;
  log_odds_delta: number;
  detail: string;
}

export interface QuantPriorResult {
  empirical_base_rate_pct: number;
  alpha_20d_pct: number;
  alpha_60d_pct: number;
  vol_adj_trend_z: number;
  rsi_signal_z: number;
  peer_valuation_z: number;
  beta_risk_z: number;
  quant_composite_z: number;
  quant_prior_prob_pct: number;
  walk_forward_brier_score: number;
  naive_brier_baseline: number;
  walk_forward_windows: number;
  win_loss_payoff_ratio: number;
}

export interface VerificationStats {
  total_claims: number;
  verified_claims: number;
  stripped_hallucinations: number;
  numeric_tieout_pct: number;
  integrity_score_pct: number;
}

export interface JudgeVerdict {
  direction: Direction;
  probability_pct: number;
  confidence_low: number;
  confidence_high: number;
  horizon_weeks: number;
  synthesis: string;
  key_drivers: CitedClaim[];
  what_would_change_our_mind: string[];
  resolved_contradictions: string[];
  quant_prior: QuantPriorResult;
  waterfall: BayesianWaterfallStep[];
}

export interface PeerBenchmark {
  ticker: string;
  name: string;
  current_price: number;
  pe_ratio?: number | null;
  pb_ratio?: number | null;
  roe_pct?: number | null;
  return_3m_pct: number;
  is_target: boolean;
}

export interface SparklinePoint {
  date: string;
  close: number;
  stock_indexed: number;
  nifty_indexed: number;
  benchmark_close?: number | null;
}

export interface MarketSnapshot {
  ticker: string;
  company_name: string;
  sector: string;
  currency: string;
  current_price: number;
  previous_close: number;
  change_pct: number;
  day_high: number;
  day_low: number;
  week_52_high: number;
  week_52_low: number;
  market_cap_cr?: number | null;
  pe_ratio?: number | null;
  pb_ratio?: number | null;
  roe_pct?: number | null;
  debt_to_equity?: number | null;
  volatility_30d_pct: number;
  beta_vs_nifty: number;
  max_drawdown_1y_pct: number;
  rsi_14: number;
  sma_50: number;
  sma_200: number;
  return_1m_pct: number;
  return_3m_pct: number;
  return_1y_pct: number;
  nifty_price: number;
  nifty_change_pct: number;
  freshness: 'LIVE' | 'CACHED' | 'SYNTHETIC';
  fetched_at_ist: string;
  data_source: string;
  peers: PeerBenchmark[];
  sparkline: SparklinePoint[];
}

export interface StressScenario {
  name: string;
  shock_description: string;
  portfolio_impact_inr: number;
  portfolio_impact_pct: number;
  affected_holdings: string;
}

export interface MonteCarloBin {
  bucket_label: string;
  midpoint_pct: number;
  count: number;
  is_var_tail: boolean;
}

export interface PortfolioPosition {
  ticker: string;
  company_name: string;
  sector: string;
  shares: number;
  avg_price: number;
  current_price: number;
  market_value: number;
  weight_pct: number;
  unrealized_pnl_inr: number;
  unrealized_pnl_pct: number;
}

export interface SectorExposure {
  sector: string;
  weight_pct: number;
  limit_pct: number;
}

export interface PortfolioSummary {
  virtual_capital_inr: number;
  cash_inr: number;
  cash_pct: number;
  min_cash_required_pct: number;
  invested_value_inr: number;
  total_value_inr: number;
  total_pnl_inr: number;
  total_pnl_pct: number;
  max_drawdown_pct: number;
  circuit_breaker_active: boolean;
  proposed_action: string;
  proposed_shares: number;
  proposed_weight_pct: number;
  kelly_raw_pct: number;
  var_95_inr: number;
  var_95_pct: number;
  cvar_95_inr: number;
  cvar_95_pct: number;
  sector_hhi: number;
  monte_carlo_paths: number;
  monte_carlo_bins: MonteCarloBin[];
  risk_rationale: string;
  positions: PortfolioPosition[];
  sector_exposures: SectorExposure[];
  stress_tests: StressScenario[];
}

export interface RetailExplanation {
  english_simple: string;
  hindi_devanagari: string;
  hinglish: string;
  rupee_10k_example: string;
  compliance_rewrites: number;
}

export interface PipelineStepTiming {
  step: string;
  duration_ms: number;
  detail: string;
}

export interface RunDelta {
  previous_probability_pct: number;
  current_probability_pct: number;
  delta_pct: number;
  previous_direction: Direction;
  current_direction: Direction;
  previous_var_95_pct?: number | null;
  current_var_95_pct?: number | null;
  newly_quarantined_count: number;
  reason: string;
  shock_title: string;
}

export interface TelemetryInfo {
  provider: string;
  fast_model: string;
  reasoning_model: string;
  total_tokens: number;
  estimated_cost_inr: number;
  total_latency_ms: number;
  spotlight_nonce: string;
  canary_status: string;
  verification_stats: VerificationStats;
}

export interface MarketShockInput {
  title: string;
  source: string;
  content: string;
  url?: string;
  shock_kind?: string;
}

export interface ShockPreset {
  id: string;
  label: string;
  kind: 'real' | 'fake' | 'poisoned';
  shock: MarketShockInput;
}

export interface TickerOption {
  ticker: string;
  name: string;
  sector: string;
}

export interface PresetsResponse {
  tickers: TickerOption[];
  shock_presets: ShockPreset[];
}

export interface AnalyzeRequest {
  ticker: string;
  shocks: MarketShockInput[];
  execute_paper_trade?: boolean;
  previous_probability_pct?: number | null;
  previous_direction?: Direction | null;
  previous_var_95_pct?: number | null;
}

export interface AnalyzeResponse {
  run_id: string;
  ticker: string;
  timestamp_ist: string;
  market: MarketSnapshot;
  accepted_evidence: EvidenceDocument[];
  quarantined_items: QuarantineEntry[];
  qllm_extractions: QLLMExtraction[];
  debate: AgentArgument[];
  verdict: JudgeVerdict;
  evidence_matrix: CitedClaim[];
  portfolio: PortfolioSummary;
  retail_explanation: RetailExplanation;
  pipeline_timings: PipelineStepTiming[];
  run_delta?: RunDelta | null;
  telemetry: TelemetryInfo;
}
