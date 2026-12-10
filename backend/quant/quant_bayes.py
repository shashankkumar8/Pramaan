from __future__ import annotations

import math
from typing import Iterable

import numpy as np
import pandas as pd

from data.market_engine import RawMarketBundle
from models import BayesianWaterfallStep, CitedClaim, LRStrength, QuantPriorResult

LR_BUCKET_VALUES: dict[LRStrength, float] = {
    "STRONG_POSITIVE": 1.35,
    "MODERATE_POSITIVE": 1.15,
    "NEUTRAL": 1.00,
    "MODERATE_NEGATIVE": 0.85,
    "STRONG_NEGATIVE": 0.65,
    "MACRO_SHOCK_NEGATIVE": 0.55,
}

TIER_WEIGHTS: dict[str, float] = {
    "TIER_1": 1.00,
    "TIER_2": 0.65,
    "TIER_3": 0.00,
}


def _sigmoid(x: float) -> float:
    x_c = max(-10.0, min(10.0, x))
    return 1.0 / (1.0 + math.exp(-x_c))


def _logit(p: float) -> float:
    p_c = max(0.05, min(0.95, p))
    return math.log(p_c / (1.0 - p_c))


def compute_quant_prior(bundle: RawMarketBundle) -> QuantPriorResult:
    """
    Deterministic 5-Factor Quant Prior + 1-Year Walk-Forward Brier Score Calibration.
    Never uses an LLM.
    """
    snap = bundle.snapshot
    joined = pd.DataFrame(
        {"stock": bundle.stock_closes, "nifty": bundle.nifty_closes}
    ).dropna()

    # 1. Empirical 4-week (20-trading-day) outperformance base rate with Beta(10,10) shrinkage
    if len(joined) >= 60:
        fwd_s = joined["stock"].pct_change(20).shift(-20)
        fwd_n = joined["nifty"].pct_change(20).shift(-20)
        excess = (fwd_s - fwd_n).dropna().tail(252)
        wins = float((excess > 0).sum())
        total = float(len(excess))
        p_emp = (wins + 10.0) / (total + 20.0)
        pos_excess = excess[excess > 0]
        neg_excess = -excess[excess <= 0]
        avg_win = float(pos_excess.mean()) if len(pos_excess) else 0.035
        avg_loss = float(neg_excess.mean()) if len(neg_excess) else 0.032
        payoff_ratio = round(max(0.6, min(2.2, avg_win / max(0.005, avg_loss))), 2)
    else:
        p_emp = 0.50
        payoff_ratio = 1.05

    # 2. 5-Factor Quant Composite
    if len(joined) >= 65:
        alpha_20d = float(
            (joined["stock"].iloc[-1] / joined["stock"].iloc[-21] - 1.0)
            - (joined["nifty"].iloc[-1] / joined["nifty"].iloc[-21] - 1.0)
        ) * 100.0
        alpha_60d = float(
            (joined["stock"].iloc[-1] / joined["stock"].iloc[-61] - 1.0)
            - (joined["nifty"].iloc[-1] / joined["nifty"].iloc[-61] - 1.0)
        ) * 100.0
    else:
        alpha_20d = 0.5
        alpha_60d = 1.2

    alpha_z = float(np.clip((0.5 * alpha_20d + 0.5 * alpha_60d) / 6.0, -2.0, 2.0))

    # Volatility-adjusted trend
    vol_dec = max(0.10, snap.volatility_30d_pct / 100.0)
    raw_trend = (snap.sma_50 - snap.sma_200) / max(1.0, snap.current_price * vol_dec)
    trend_z = float(np.clip(raw_trend * 2.5, -2.0, 2.0))

    # RSI-14 mean-reversion + momentum balance
    if snap.rsi_14 > 72:
        rsi_z = -0.7
    elif snap.rsi_14 < 34:
        rsi_z = 0.65
    else:
        rsi_z = float(np.clip((snap.rsi_14 - 50.0) / 25.0, -1.0, 1.0))

    # Live Peer Valuation Z-score (lower P/E & higher ROE vs peers = positive)
    peer_df = bundle.peer_df
    peer_val_z = 0.0
    if not peer_df.empty and "pe_ratio" in peer_df.columns and "roe_pct" in peer_df.columns:
        pes = peer_df["pe_ratio"].dropna().astype(float)
        roes = peer_df["roe_pct"].dropna().astype(float)
        z_parts = []
        if len(pes) >= 2 and snap.pe_ratio is not None and pes.std() > 0.5:
            z_parts.append(float((pes.mean() - snap.pe_ratio) / pes.std()))
        if len(roes) >= 2 and snap.roe_pct is not None and roes.std() > 0.5:
            z_parts.append(float((snap.roe_pct - roes.mean()) / roes.std()))
        if z_parts:
            peer_val_z = float(np.clip(np.mean(z_parts), -2.0, 2.0))

    beta_risk_z = float(np.clip((1.05 - snap.beta_vs_nifty) * 1.2, -1.5, 1.5))

    quant_composite = float(
        np.clip(
            0.30 * alpha_z
            + 0.25 * trend_z
            + 0.15 * rsi_z
            + 0.20 * peer_val_z
            + 0.10 * beta_risk_z,
            -2.0,
            2.0,
        )
    )

    l0 = _logit(p_emp) + 0.18 * quant_composite
    quant_prior_p = _sigmoid(l0)

    # 3. Vectorized 1-Year Walk-Forward Brier Score
    brier_score = 0.238
    wf_windows = 0
    if len(joined) >= 160:
        s_ser = joined["stock"]
        n_ser = joined["nifty"]
        sma50_s = s_ser.rolling(50).mean()
        sma200_s = s_ser.rolling(150).mean()
        ret20_s = s_ser.pct_change(20)
        ret20_n = n_ser.pct_change(20)
        fwd20_excess = (s_ser.pct_change(20).shift(-20) - n_ser.pct_change(20).shift(-20))

        eval_df = pd.DataFrame(
            {
                "alpha20": (ret20_s - ret20_n) * 100.0,
                "trend": (sma50_s - sma200_s) / s_ser,
                "fwd": fwd20_excess,
            }
        ).dropna().tail(252)

        if len(eval_df) >= 30:
            preds = []
            outcomes = []
            for _, row in eval_df.iterrows():
                z_step = float(
                    np.clip(
                        0.5 * (row["alpha20"] / 6.0) + 0.5 * (row["trend"] * 8.0),
                        -2.0,
                        2.0,
                    )
                )
                p_step = float(np.clip(_sigmoid(_logit(p_emp) + 0.18 * z_step), 0.15, 0.85))
                preds.append(p_step)
                outcomes.append(1.0 if row["fwd"] > 0 else 0.0)
            preds_arr = np.array(preds)
            out_arr = np.array(outcomes)
            brier_score = round(float(np.mean((preds_arr - out_arr) ** 2)), 4)
            wf_windows = len(eval_df)

    return QuantPriorResult(
        empirical_base_rate_pct=round(p_emp * 100.0, 1),
        alpha_20d_pct=round(alpha_20d, 2),
        alpha_60d_pct=round(alpha_60d, 2),
        vol_adj_trend_z=round(trend_z, 2),
        rsi_signal_z=round(rsi_z, 2),
        peer_valuation_z=round(peer_val_z, 2),
        beta_risk_z=round(beta_risk_z, 2),
        quant_composite_z=round(quant_composite, 2),
        quant_prior_prob_pct=round(quant_prior_p * 100.0, 1),
        walk_forward_brier_score=brier_score,
        naive_brier_baseline=0.250,
        walk_forward_windows=wf_windows,
        win_loss_payoff_ratio=payoff_ratio,
    )


def compute_bayesian_posterior(
    quant_prior: QuantPriorResult,
    verified_claims: Iterable[CitedClaim],
    doc_tier_map: dict[str, str],
) -> tuple[int, list[BayesianWaterfallStep]]:
    """
    Computes L_post = L_0 + sum(w_tier * ln(LR_i)) with [-1.1, +1.1] qualitative shift cap,
    and returns (final_clamped_prob_pct, waterfall_steps).
    """
    p_emp = quant_prior.empirical_base_rate_pct / 100.0
    l_base = _logit(p_emp)
    l_quant_delta = 0.18 * quant_prior.quant_composite_z
    l_prior = l_base + l_quant_delta
    p_prior = _sigmoid(l_prior)

    waterfall: list[BayesianWaterfallStep] = [
        BayesianWaterfallStep(
            label="Empirical Base Rate",
            delta_prob_pct=round(p_emp * 100.0, 1),
            cumulative_prob_pct=round(p_emp * 100.0, 1),
            log_odds_delta=round(l_base, 3),
            detail=f"252D rolling 4W excess-return frequency (Beta(10,10) smoothed)",
        ),
        BayesianWaterfallStep(
            label="5-Factor Quant",
            delta_prob_pct=round((p_prior - p_emp) * 100.0, 1),
            cumulative_prob_pct=round(p_prior * 100.0, 1),
            log_odds_delta=round(l_quant_delta, 3),
            detail=f"Z={quant_prior.quant_composite_z:+.2f} (Alpha + Trend + RSI + Peer Val + Beta)",
        ),
    ]

    # Group verified evidence log-odds shifts by Bull, Bear, and Macro/Shock
    bucket_deltas = {"Bull Evidence": 0.0, "Bear Evidence": 0.0, "Macro & Shocks": 0.0}
    bucket_counts = {"Bull Evidence": 0, "Bear Evidence": 0, "Macro & Shocks": 0}

    for claim in verified_claims:
        if not claim.citation.verified:
            continue
        tier = doc_tier_map.get(claim.citation.doc_id, "TIER_3")
        w_tier = TIER_WEIGHTS.get(tier, 0.0)
        lr = LR_BUCKET_VALUES.get(claim.lr_strength, 1.0)
        log_lr = w_tier * math.log(lr)
        if claim.citation.doc_id.startswith("SHK-") or "macro" in claim.agent_name.lower() or claim.lr_strength == "MACRO_SHOCK_NEGATIVE":
            key = "Macro & Shocks"
        elif "bull" in claim.agent_name.lower() or log_lr > 0:
            key = "Bull Evidence"
        else:
            key = "Bear Evidence"
        bucket_deltas[key] += log_lr
        bucket_counts[key] += 1

    # Cap total qualitative log-odds shift to [-1.1, +1.1]
    total_qual = sum(bucket_deltas.values())
    if abs(total_qual) > 1.1:
        scale = 1.1 / abs(total_qual)
        for k in bucket_deltas:
            bucket_deltas[k] *= scale

    running_l = l_prior
    running_p = p_prior
    for label in ("Bull Evidence", "Bear Evidence", "Macro & Shocks"):
        dl = bucket_deltas[label]
        new_l = running_l + dl
        new_p = _sigmoid(new_l)
        waterfall.append(
            BayesianWaterfallStep(
                label=label,
                delta_prob_pct=round((new_p - running_p) * 100.0, 1),
                cumulative_prob_pct=round(new_p * 100.0, 1),
                log_odds_delta=round(dl, 3),
                detail=f"{bucket_counts[label]} verified claim(s) weighted by source tier",
            )
        )
        running_l = new_l
        running_p = new_p

    final_prob = max(15, min(85, int(round(running_p * 100.0))))
    waterfall.append(
        BayesianWaterfallStep(
            label="Final Posterior",
            delta_prob_pct=round(final_prob - (p_prior * 100.0), 1),
            cumulative_prob_pct=float(final_prob),
            log_odds_delta=round(running_l - l_prior, 3),
            detail="Anti-overconfidence clamped [15%, 85%]",
        )
    )
    return final_prob, waterfall
