import React from 'react';
import { Briefcase, RotateCcw, Shield, TrendingDown } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { PortfolioSummary } from '../types';

interface MonteCarloRiskPanelProps {
  portfolio: PortfolioSummary;
  onExecutePaperTrade: () => void;
  onResetPortfolio: () => void;
  loading: boolean;
}

export const MonteCarloRiskPanel: React.FC<MonteCarloRiskPanelProps> = ({
  portfolio,
  onExecutePaperTrade,
  onResetPortfolio,
  loading,
}) => {
  const canExecute = portfolio.proposed_shares !== 0;

  return (
    <section className="border border-[#E2DDD3] bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2DDD3] pb-3">
        <div>
          <div className="flex items-center gap-2">
            <Briefcase className="h-4 w-4 text-[#0F172A]" />
            <h2 className="font-editorial text-2xl text-[#141413]">
              1,000-Path Monte Carlo VaR &amp; Paper Portfolio
            </h2>
          </div>
          <p className="text-xs text-[#52504B]">
            Cholesky-correlated covariance simulation + Volatility-Targeted Kelly locked inside 15% stock / 30% sector / -10% drawdown caps.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={loading}
            onClick={onResetPortfolio}
            className="flex items-center gap-1 rounded-[2px] border border-[#E2DDD3] bg-white px-2.5 py-1.5 text-xs font-medium text-[#52504B] hover:border-[#0F172A] hover:text-[#141413]"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset ₹10L
          </button>
          <button
            type="button"
            disabled={loading || !canExecute}
            onClick={onExecutePaperTrade}
            className="rounded-[2px] bg-[#0F172A] px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#1E293B] disabled:opacity-40"
          >
            Execute Paper Proposal
          </button>
        </div>
      </div>

      {/* Capital & VaR Telemetry Strip */}
      <div className="mt-4 grid grid-cols-2 gap-2.5 sm:grid-cols-5">
        <div className="border border-[#E2DDD3] bg-[#F7F4EE] p-2.5">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-[#52504B]">
            Total Paper Value
          </div>
          <div className="font-mono-num mt-0.5 text-sm font-bold text-[#141413]">
            ₹{portfolio.total_value_inr.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
          </div>
          <div className={`font-mono-num text-[11px] ${portfolio.total_pnl_inr >= 0 ? 'text-[#14532D]' : 'text-[#991B1B]'}`}>
            {portfolio.total_pnl_inr >= 0 ? '+' : ''}
            ₹{portfolio.total_pnl_inr.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
          </div>
        </div>

        <div className="border border-[#E2DDD3] bg-[#FEF2F2] p-2.5">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-[#991B1B]">
            95% 4W VaR
          </div>
          <div className="font-mono-num mt-0.5 text-sm font-bold text-[#991B1B]">
            {portfolio.var_95_pct.toFixed(2)}%
          </div>
          <div className="font-mono-num text-[11px] text-[#991B1B]">
            ₹{portfolio.var_95_inr.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
          </div>
        </div>

        <div className="border border-[#E2DDD3] bg-[#FEF2F2] p-2.5">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-[#991B1B]">
            95% CVaR (ES)
          </div>
          <div className="font-mono-num mt-0.5 text-sm font-bold text-[#991B1B]">
            {portfolio.cvar_95_pct.toFixed(2)}%
          </div>
          <div className="font-mono-num text-[11px] text-[#991B1B]">
            ₹{portfolio.cvar_95_inr.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
          </div>
        </div>

        <div className="border border-[#E2DDD3] bg-[#F7F4EE] p-2.5">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-[#52504B]">
            Cash / Sector HHI
          </div>
          <div className="font-mono-num mt-0.5 text-sm font-bold text-[#141413]">
            {portfolio.cash_pct.toFixed(1)}% cash
          </div>
          <div className="font-mono-num text-[11px] text-[#52504B]">
            HHI: {portfolio.sector_hhi.toFixed(0)} | Min {portfolio.min_cash_required_pct.toFixed(0)}%
          </div>
        </div>

        <div className="border border-[#E2DDD3] bg-[#F7F4EE] p-2.5">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-[#52504B]">
            Paper Proposal
          </div>
          <div className="font-mono-num mt-0.5 text-xs font-bold text-[#0F172A]">
            {portfolio.proposed_action}
          </div>
          <div className="font-mono-num text-[11px] text-[#52504B]">
            Weight: {portfolio.proposed_weight_pct >= 0 ? '+' : ''}{portfolio.proposed_weight_pct.toFixed(1)}%
          </div>
        </div>
      </div>

      {/* Monte Carlo Distribution Histogram */}
      {portfolio.monte_carlo_bins.length > 0 && (
        <div className="mt-4 border border-[#E2DDD3] bg-[#F7F4EE] p-3">
          <div className="mb-1.5 flex flex-wrap items-center justify-between gap-2 text-[11px]">
            <span className="font-bold uppercase tracking-wider text-[#141413]">
              1,000-Path Correlated 20-Day Return Distribution (Crimson = 95% VaR Tail)
            </span>
            <span className="font-mono-num text-[#991B1B] font-semibold">
              VaR Threshold: {portfolio.var_95_pct.toFixed(2)}%
            </span>
          </div>
          <div className="h-40 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={portfolio.monte_carlo_bins} margin={{ top: 6, right: 6, left: -22, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2DDD3" vertical={false} />
                <XAxis dataKey="bucket_label" tick={{ fontSize: 9, fill: '#52504B' }} interval={2} />
                <YAxis tick={{ fontSize: 10, fill: '#52504B' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#FFFFFF',
                    borderColor: '#E2DDD3',
                    fontSize: '11px',
                  }}
                  formatter={(val: unknown) => [`${val} simulated paths`, 'Frequency']}
                />
                <Bar dataKey="count" radius={[2, 2, 0, 0]}>
                  {portfolio.monte_carlo_bins.map((b, i) => (
                    <Cell key={i} fill={b.is_var_tail ? '#991B1B' : '#0F172A'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      <div className="mt-3 flex items-start gap-2 border border-[#E2DDD3] bg-[#F7F4EE] px-3 py-2 text-xs text-[#52504B]">
        <Shield className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#14532D]" />
        <span className="font-mono-num text-[11px]">{portfolio.risk_rationale}</span>
      </div>

      {/* Holdings & Sector Caps */}
      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <div>
          <div className="mb-1.5 text-[11px] font-bold uppercase tracking-wider text-[#52504B]">
            Paper Positions (15% Single-Stock Cap)
          </div>
          <div className="border border-[#E2DDD3]">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-[#E2DDD3] bg-[#F7F4EE] text-[10px] uppercase text-[#52504B]">
                <tr>
                  <th className="px-2.5 py-1.5">Ticker</th>
                  <th className="px-2.5 py-1.5 text-right">Qty</th>
                  <th className="px-2.5 py-1.5 text-right">Value</th>
                  <th className="px-2.5 py-1.5 text-right">Weight</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2DDD3]">
                {portfolio.positions.map((pos) => (
                  <tr key={pos.ticker}>
                    <td className="font-mono-num px-2.5 py-1.5 font-semibold text-[#141413]">
                      {pos.ticker}
                    </td>
                    <td className="font-mono-num px-2.5 py-1.5 text-right">{pos.shares}</td>
                    <td className="font-mono-num px-2.5 py-1.5 text-right">
                      ₹{pos.market_value.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
                    </td>
                    <td className="font-mono-num px-2.5 py-1.5 text-right font-medium">
                      {pos.weight_pct.toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div>
          <div className="mb-1.5 text-[11px] font-bold uppercase tracking-wider text-[#52504B]">
            Sector Exposure vs 30% Cap
          </div>
          <div className="space-y-2 border border-[#E2DDD3] bg-[#F7F4EE] p-3">
            {portfolio.sector_exposures.map((sec) => (
              <div key={sec.sector}>
                <div className="flex justify-between text-xs">
                  <span className="font-medium text-[#141413]">{sec.sector}</span>
                  <span className="font-mono-num text-[#52504B]">
                    {sec.weight_pct.toFixed(1)}% / {sec.limit_pct.toFixed(0)}%
                  </span>
                </div>
                <div className="mt-1 h-2 w-full bg-[#E2DDD3]">
                  <div
                    className={`h-full ${sec.weight_pct > 25 ? 'bg-[#92400E]' : 'bg-[#0F172A]'}`}
                    style={{ width: `${Math.min(100, (sec.weight_pct / sec.limit_pct) * 100)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 3 Deterministic Stress Tests */}
      <div className="mt-4">
        <div className="mb-1.5 flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-[#52504B]">
          <TrendingDown className="h-3.5 w-3.5 text-[#991B1B]" />
          3-Scenario Deterministic Stress Matrix
        </div>
        <div className="grid gap-2.5 sm:grid-cols-3">
          {portfolio.stress_tests.map((st) => (
            <div key={st.name} className="border border-[#E2DDD3] bg-[#FEF2F2]/40 p-3">
              <div className="text-xs font-bold text-[#141413]">{st.name}</div>
              <div className="font-mono-num mt-1 text-base font-semibold text-[#991B1B]">
                ₹{st.portfolio_impact_inr.toLocaleString('en-IN', { maximumFractionDigits: 0 })} ({st.portfolio_impact_pct.toFixed(2)}%)
              </div>
              <p className="mt-1 text-[11px] leading-snug text-[#52504B]">{st.shock_description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};
