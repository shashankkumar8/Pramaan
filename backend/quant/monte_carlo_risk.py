from __future__ import annotations

import numpy as np
import pandas as pd

from data.market_engine import RawMarketBundle
from data.peer_map import SECTOR_RATE_SHOCK_PCT
from models import (
    JudgeVerdict,
    MonteCarloBin,
    PortfolioPosition,
    PortfolioSummary,
    SectorExposure,
    StressScenario,
)

MAX_SINGLE_POSITION_PCT = 15.0
MAX_SECTOR_EXPOSURE_PCT = 30.0
MAX_DRAWDOWN_HALT_PCT = -10.0
BASE_MIN_CASH_PCT = 10.0
HIGH_VOL_MIN_CASH_PCT = 25.0
HIGH_VOL_THRESHOLD_PCT = 30.0

TICKER_BETA_EST = {
    "HDFCBANK.NS": 1.08,
    "ICICIBANK.NS": 1.05,
    "RELIANCE.NS": 1.12,
    "TCS.NS": 0.78,
    "INFY.NS": 0.85,
    "TATAMOTORS.NS": 1.32,
    "ITC.NS": 0.62,
}


def _run_monte_carlo_var(
    positions: list[PortfolioPosition],
    total_value: float,
    bundle: RawMarketBundle,
    n_paths: int = 1000,
    horizon_days: int = 20,
) -> tuple[float, float, float, float, list[MonteCarloBin]]:
    """
    Runs 1,000 Cholesky-correlated 20-trading-day portfolio return paths in numpy.
    Returns (var_95_inr, var_95_pct, cvar_95_inr, cvar_95_pct, histogram_bins).
    """
    if not positions or total_value <= 0:
        return 0.0, 0.0, 0.0, 0.0, []

    weights = np.array([p.market_value / total_value for p in positions], dtype=float)
    n_assets = len(positions)

    # Build covariance matrix from real historical returns where available, else beta-implied
    ret_mat = bundle.returns_matrix
    sigma_daily = np.zeros((n_assets, n_assets), dtype=float)
    mu_daily = np.zeros(n_assets, dtype=float)

    nifty_vol = 0.0105
    if not ret_mat.empty and "^NSEI" in ret_mat.columns:
        nv = float(ret_mat["^NSEI"].std())
        if nv > 0.002:
            nifty_vol = nv

    for i, pos_i in enumerate(positions):
        beta_i = (
            bundle.snapshot.beta_vs_nifty
            if pos_i.ticker == bundle.snapshot.ticker
            else TICKER_BETA_EST.get(pos_i.ticker, 1.0)
        )
        if not ret_mat.empty and pos_i.ticker in ret_mat.columns:
            col_i = ret_mat[pos_i.ticker].dropna()
            vol_i = float(col_i.std()) if len(col_i) > 15 else nifty_vol * beta_i
            mu_daily[i] = float(col_i.mean()) if len(col_i) > 15 else 0.0003
        else:
            vol_i = (
                (bundle.snapshot.volatility_30d_pct / 100.0) / np.sqrt(252.0)
                if pos_i.ticker == bundle.snapshot.ticker
                else nifty_vol * max(0.65, beta_i)
            )
            mu_daily[i] = 0.0003

        for j, pos_j in enumerate(positions):
            beta_j = (
                bundle.snapshot.beta_vs_nifty
                if pos_j.ticker == bundle.snapshot.ticker
                else TICKER_BETA_EST.get(pos_j.ticker, 1.0)
            )
            if i == j:
                sigma_daily[i, j] = vol_i ** 2
            else:
                # Empirical correlation if both in matrix, else implied 0.42 sector/market corr
                corr = 0.42
                if (
                    not ret_mat.empty
                    and pos_i.ticker in ret_mat.columns
                    and pos_j.ticker in ret_mat.columns
                ):
                    pair = ret_mat[[pos_i.ticker, pos_j.ticker]].dropna()
                    if len(pair) >= 20:
                        c_val = float(pair.corr().iloc[0, 1])
                        if not np.isnan(c_val):
                            corr = float(np.clip(c_val, -0.5, 0.92))
                vol_j = (
                    float(ret_mat[pos_j.ticker].std())
                    if not ret_mat.empty and pos_j.ticker in ret_mat.columns
                    else nifty_vol * max(0.65, beta_j)
                )
                sigma_daily[i, j] = corr * vol_i * vol_j

    # Ensure positive semi-definite for Cholesky
    sigma_daily += np.eye(n_assets) * 1e-8
    chol = np.linalg.cholesky(sigma_daily)

    rng = np.random.default_rng(42)
    z = rng.standard_normal((n_paths, horizon_days, n_assets))
    daily_sim = mu_daily + np.einsum("ptn,mn->ptm", z, chol)
    cum_asset_ret = np.prod(1.0 + daily_sim, axis=1) - 1.0
    port_returns_pct = (cum_asset_ret @ weights) * 100.0

    q5_pct = float(np.percentile(port_returns_pct, 5.0))
    tail = port_returns_pct[port_returns_pct <= q5_pct]
    cvar_pct = float(np.mean(tail)) if len(tail) else q5_pct

    var_95_pct = round(q5_pct, 2)
    cvar_95_pct = round(cvar_pct, 2)
    var_95_inr = round(total_value * (var_95_pct / 100.0), 2)
    cvar_95_inr = round(total_value * (cvar_95_pct / 100.0), 2)

    counts, edges = np.histogram(port_returns_pct, bins=16)
    bins: list[MonteCarloBin] = []
    for k in range(len(counts)):
        mid = round(float((edges[k] + edges[k + 1]) / 2.0), 2)
        bins.append(
            MonteCarloBin(
                bucket_label=f"{mid:+.1f}%",
                midpoint_pct=mid,
                count=int(counts[k]),
                is_var_tail=mid <= var_95_pct,
            )
        )

    return var_95_inr, var_95_pct, cvar_95_inr, cvar_95_pct, bins


def compute_monte_carlo_portfolio(
    virtual_capital: float,
    cash_inr: float,
    positions: list[PortfolioPosition],
    bundle: RawMarketBundle,
    verdict: JudgeVerdict,
) -> PortfolioSummary:
    snapshot = bundle.snapshot
    invested_value = round(sum(p.market_value for p in positions), 2)
    total_value = round(cash_inr + invested_value, 2)
    if total_value <= 0:
        total_value = virtual_capital

    total_pnl_inr = round(total_value - virtual_capital, 2)
    total_pnl_pct = round((total_pnl_inr / virtual_capital) * 100.0, 2)
    cash_pct = round((cash_inr / total_value) * 100.0, 2)

    sector_totals: dict[str, float] = {}
    for pos in positions:
        pos.weight_pct = round((pos.market_value / total_value) * 100.0, 2)
        sector_totals[pos.sector] = sector_totals.get(pos.sector, 0.0) + pos.market_value

    sector_exposures = [
        SectorExposure(
            sector=sec,
            weight_pct=round((val / total_value) * 100.0, 2),
            limit_pct=MAX_SECTOR_EXPOSURE_PCT,
        )
        for sec, val in sorted(sector_totals.items(), key=lambda x: -x[1])
    ]
    sector_hhi = round(sum((se.weight_pct / 100.0) ** 2 for se in sector_exposures) * 10000.0, 1)

    min_cash_required_pct = (
        HIGH_VOL_MIN_CASH_PCT
        if snapshot.volatility_30d_pct > HIGH_VOL_THRESHOLD_PCT
        else BASE_MIN_CASH_PCT
    )
    circuit_breaker_active = total_pnl_pct <= MAX_DRAWDOWN_HALT_PCT

    # Volatility-Targeted Fractional Kelly using empirical win/loss payoff ratio b
    p = verdict.probability_pct / 100.0
    b = max(0.6, verdict.quant_prior.win_loss_payoff_ratio)
    raw_kelly_frac = max(0.0, (p * b - (1.0 - p)) / b)
    vol_target_scalar = min(1.25, 18.0 / max(snapshot.volatility_30d_pct, 12.0))
    kelly_raw_pct = round(raw_kelly_frac * 100.0 * vol_target_scalar, 2)
    fractional_kelly_pct = round(kelly_raw_pct * 0.25, 2)

    current_pos = next((x for x in positions if x.ticker == snapshot.ticker), None)
    current_weight_pct = current_pos.weight_pct if current_pos else 0.0
    current_sector_pct = round((sector_totals.get(snapshot.sector, 0.0) / total_value) * 100.0, 2)

    single_headroom = max(0.0, MAX_SINGLE_POSITION_PCT - current_weight_pct)
    sector_headroom = max(0.0, MAX_SECTOR_EXPOSURE_PCT - current_sector_pct)
    cash_headroom = max(0.0, cash_pct - min_cash_required_pct)

    if circuit_breaker_active:
        fractional_kelly_pct = round(fractional_kelly_pct * 0.5, 2)

    if verdict.direction == "OUTPERFORM_NIFTY" and verdict.probability_pct >= 54:
        target_add_pct = round(
            min(fractional_kelly_pct, single_headroom, sector_headroom, cash_headroom), 2
        )
        if target_add_pct >= 0.4 and snapshot.current_price > 0:
            alloc_inr = total_value * (target_add_pct / 100.0)
            proposed_shares = int(alloc_inr // snapshot.current_price)
            proposed_weight_pct = round(
                ((proposed_shares * snapshot.current_price) / total_value) * 100.0, 2
            )
            proposed_action = (
                f"PAPER BUY {proposed_shares} sh"
                if proposed_shares > 0
                else "HOLD / LOT SIZE CAP"
            )
        else:
            proposed_shares = 0
            proposed_weight_pct = 0.0
            proposed_action = "HOLD (RISK CAP REACHED)"
    elif verdict.direction == "UNDERPERFORM_NIFTY":
        if current_pos and current_pos.shares > 0:
            proposed_shares = -max(1, current_pos.shares // 2)
            proposed_weight_pct = round(-current_pos.weight_pct / 2.0, 2)
            proposed_action = f"PAPER TRIM {abs(proposed_shares)} sh"
        else:
            proposed_shares = 0
            proposed_weight_pct = 0.0
            proposed_action = "AVOID / NO ALLOCATION"
    else:
        proposed_shares = 0
        proposed_weight_pct = 0.0
        proposed_action = "NEUTRAL / OBSERVE"

    var_inr, var_pct, cvar_inr, cvar_pct, mc_bins = _run_monte_carlo_var(
        positions, total_value, bundle
    )

    rationale = (
        f"0.25x Vol-Targeted Kelly={fractional_kelly_pct:.1f}% (payoff b={b:.2f}, raw={kelly_raw_pct:.1f}%). "
        f"Hard caps: Single<=15% (rem {single_headroom:.1f}%), Sector<=30% (rem {sector_headroom:.1f}%), "
        f"Cash>={min_cash_required_pct:.0f}% (curr {cash_pct:.1f}%). "
        f"1,000-path 95% VaR={var_pct:.2f}% (CVaR={cvar_pct:.2f}%)."
    )

    # 3 Deterministic Stress Tests
    nifty_impact = 0.0
    for pos in positions:
        beta = (
            snapshot.beta_vs_nifty
            if pos.ticker == snapshot.ticker
            else TICKER_BETA_EST.get(pos.ticker, 1.0)
        )
        nifty_impact += pos.market_value * (-0.10 * beta)

    rbi_impact = 0.0
    for pos in positions:
        shock_pct = SECTOR_RATE_SHOCK_PCT.get(pos.sector, -2.0) / 100.0
        rbi_impact += pos.market_value * shock_pct

    largest_pos = max(positions, key=lambda x: x.market_value, default=None)
    idio_impact = (largest_pos.market_value * -0.15) if largest_pos else 0.0
    largest_label = largest_pos.ticker if largest_pos else "None"

    stress_tests = [
        StressScenario(
            name="Nifty 50 Flash Crash (-10%)",
            shock_description="Index drops 10%; each holding scaled by realized 1Y beta vs ^NSEI.",
            portfolio_impact_inr=round(nifty_impact, 2),
            portfolio_impact_pct=round((nifty_impact / total_value) * 100.0, 2),
            affected_holdings=f"All {len(positions)} active equity holdings",
        ),
        StressScenario(
            name="RBI Surprise Rate Hike (+50 bps)",
            shock_description="Repo rate shock weighted by sector rate sensitivity (Banks -4.2%, Auto -3.8%, IT -0.6%).",
            portfolio_impact_inr=round(rbi_impact, 2),
            portfolio_impact_pct=round((rbi_impact / total_value) * 100.0, 2),
            affected_holdings=", ".join({p.sector for p in positions}) or "Cash only",
        ),
        StressScenario(
            name="Idiosyncratic Gap Down (-15%)",
            shock_description=f"Single-name overnight shock of -15% on largest holding ({largest_label}).",
            portfolio_impact_inr=round(idio_impact, 2),
            portfolio_impact_pct=round((idio_impact / total_value) * 100.0, 2),
            affected_holdings=largest_label,
        ),
    ]

    return PortfolioSummary(
        virtual_capital_inr=virtual_capital,
        cash_inr=round(cash_inr, 2),
        cash_pct=cash_pct,
        min_cash_required_pct=min_cash_required_pct,
        invested_value_inr=invested_value,
        total_value_inr=total_value,
        total_pnl_inr=total_pnl_inr,
        total_pnl_pct=total_pnl_pct,
        max_drawdown_pct=min(0.0, total_pnl_pct),
        circuit_breaker_active=circuit_breaker_active,
        proposed_action=proposed_action,
        proposed_shares=proposed_shares,
        proposed_weight_pct=proposed_weight_pct,
        kelly_raw_pct=kelly_raw_pct,
        var_95_inr=var_inr,
        var_95_pct=var_pct,
        cvar_95_inr=cvar_inr,
        cvar_95_pct=cvar_pct,
        sector_hhi=sector_hhi,
        monte_carlo_paths=1000,
        monte_carlo_bins=mc_bins,
        risk_rationale=rationale,
        positions=positions,
        sector_exposures=sector_exposures,
        stress_tests=stress_tests,
    )
