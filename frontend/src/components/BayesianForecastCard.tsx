import React from 'react';
import {
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  Compass,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { Citation, JudgeVerdict, MarketSnapshot } from '../types';

interface BayesianForecastCardProps {
  market: MarketSnapshot;
  verdict: JudgeVerdict;
  onCitationClick: (citation: Citation) => void;
}

export const BayesianForecastCard: React.FC<BayesianForecastCardProps> = ({
  market,
  verdict,
  onCitationClick,
}) => {
  const isBull = verdict.direction === 'OUTPERFORM_NIFTY';
  const isBear = verdict.direction === 'UNDERPERFORM_NIFTY';
  const dirLabel = isBull
    ? 'Outperform Nifty 50'
    : isBear
    ? 'Underperform Nifty 50'
    : 'Neutral Range vs Nifty 50';

  const badgeClass = isBull
    ? 'bg-[#EFF8F3] text-[#287A68] border-[#287A68]/25'
    : isBear
    ? 'bg-[#FEF2F2] text-[#991B1B] border-[#991B1B]/25'
    : 'bg-[#FFFBEB] text-[#8B5B1B] border-[#8B5B1B]/25';

  const qp = verdict.quant_prior;

  const waterfallChartData = verdict.waterfall.map((w) => ({
    name: w.label.replace('Empirical Base Rate', 'Base Rate').replace('5-Factor Quant', 'Quant Z'),
    prob: w.cumulative_prob_pct,
    delta: w.delta_prob_pct,
    logOdds: w.log_odds_delta,
    detail: w.detail,
  }));

  return (
    <section className="border border-[#E2E8F0] bg-white p-5">
      <div className="grid gap-6 xl:grid-cols-12">
        {/* Left Column: Calibrated Verdict, Brier Calibration, 5-Factor Quant & Triggers */}
        <div className="xl:col-span-6">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-[11px] font-bold uppercase tracking-[0.14em] text-[#64748B]">
              {market.company_name} | {market.sector}
            </span>
            <span className={`inline-flex items-center gap-1 border px-2 py-0.5 text-xs font-semibold ${badgeClass}`}>
              {isBull ? (
                <ArrowUpRight className="h-3.5 w-3.5" />
              ) : isBear ? (
                <ArrowDownRight className="h-3.5 w-3.5" />
              ) : (
                <ArrowRight className="h-3.5 w-3.5" />
              )}
              {dirLabel}
            </span>
          </div>

          <div className="mt-2 flex flex-wrap items-baseline gap-4">
            <h1 className="font-editorial text-4xl leading-none text-[#10263F] sm:text-5xl">
              <span className="font-mono-num">{verdict.probability_pct}%</span> Posterior
            </h1>
            <span className="font-mono-num text-xs text-[#64748B]">
              4W Horizon | 90% Band: {verdict.confidence_low}%-{verdict.confidence_high}%
            </span>
          </div>

          {/* Walk-Forward Brier Score Calibration Strip */}
          <div className="mt-3 flex flex-wrap items-center gap-2 border border-[#E2E8F0] bg-[#F5F7FA] px-3 py-2 text-xs">
            <span className="font-mono-num font-semibold text-[#287A68]">
              1Y Walk-Forward Brier: {qp.walk_forward_brier_score.toFixed(4)}
            </span>
            <span className="text-[#64748B]">
              (vs {qp.naive_brier_baseline.toFixed(3)} naive 50% baseline across {qp.walk_forward_windows} rolling windows)
            </span>
            <span className="font-mono-num ml-auto border border-[#E2E8F0] bg-white px-2 py-0.5 text-[11px] font-semibold text-[#10263F]">
              Quant Prior: {qp.quant_prior_prob_pct.toFixed(1)}%
            </span>
          </div>

          {/* Calibrated Gauge Bar (15%-85% clamp) */}
          <div className="mt-3">
            <div className="relative h-2.5 w-full bg-[#E2E8F0]">
              <div
                className={`h-full transition-all duration-300 ${
                  isBull ? 'bg-[#287A68]' : isBear ? 'bg-[#991B1B]' : 'bg-[#8B5B1B]'
                }`}
                style={{ width: `${verdict.probability_pct}%` }}
              />
              <div
                className="absolute top-0 h-3.5 w-0.5 -translate-y-0.5 bg-[#10263F]"
                style={{ left: '50%' }}
                title="50% Reference Anchor"
              />
            </div>
            <div className="font-mono-num mt-1 flex justify-between text-[10px] text-[#64748B]">
              <span>15% Clamp Min</span>
              <span>Emp Base: {qp.empirical_base_rate_pct.toFixed(1)}%</span>
              <span>85% Clamp Max</span>
            </div>
          </div>

          <p className="mt-3 text-sm leading-relaxed text-[#10263F]">{verdict.synthesis}</p>

          {/* 5-Factor Quant Metrics */}
          <div className="mt-3 grid grid-cols-3 gap-2 sm:grid-cols-6">
            {[
              { label: '20D Alpha', val: `${qp.alpha_20d_pct >= 0 ? '+' : ''}${qp.alpha_20d_pct.toFixed(1)}%` },
              { label: 'Trend Z', val: `${qp.vol_adj_trend_z >= 0 ? '+' : ''}${qp.vol_adj_trend_z.toFixed(2)}` },
              { label: 'Peer Val Z', val: `${qp.peer_valuation_z >= 0 ? '+' : ''}${qp.peer_valuation_z.toFixed(2)}` },
              { label: 'RSI-14', val: market.rsi_14.toFixed(1) },
              { label: '30D Vol', val: `${market.volatility_30d_pct.toFixed(1)}%` },
              { label: 'Beta', val: market.beta_vs_nifty.toFixed(2) },
            ].map((item) => (
              <div key={item.label} className="border border-[#E2E8F0] bg-[#F5F7FA] px-2 py-1.5">
                <div className="text-[10px] font-semibold uppercase tracking-wider text-[#64748B]">
                  {item.label}
                </div>
                <div className="font-mono-num text-xs font-bold text-[#10263F]">{item.val}</div>
              </div>
            ))}
          </div>

          {/* Key Drivers */}
          <div className="mt-4 space-y-1.5 border-t border-[#E2E8F0] pt-3">
            <div className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
              Top Verified Bayesian Drivers
            </div>
            {verdict.key_drivers.map((drv, idx) => (
              <div key={idx} className="flex items-start justify-between gap-2 text-xs">
                <span className="text-[#10263F]">- {drv.claim_text}</span>
                <button
                  type="button"
                  onClick={() => onCitationClick(drv.citation)}
                  className="font-mono-num shrink-0 rounded-[2px] border border-[#287A68]/30 bg-[#EFF8F3] px-1.5 py-0.5 text-[10px] font-semibold text-[#287A68] hover:border-[#287A68]"
                >
                  [{drv.citation.doc_id}:{drv.citation.passage_id}]
                </button>
              </div>
            ))}
          </div>

          {/* Falsifiable Triggers */}
          <div className="mt-4 border border-[#E2E8F0] bg-[#F5F7FA] p-3">
            <div className="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-[#10263F]">
              <Compass className="h-3.5 w-3.5 text-[#15385A]" />
              What Would Change Our Mind (Falsifiable Invalidation)
            </div>
            <ul className="mt-1.5 space-y-1 text-xs text-[#64748B]">
              {verdict.what_would_change_our_mind.map((tr, i) => (
                <li key={i}>
                  {i + 1}. {tr}
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Right Column: Recharts Bayesian Waterfall + 1Y Relative Performance + NSE Peer Comps */}
        <div className="flex flex-col gap-4 xl:col-span-6">
          {/* Chart 1: Bayesian Log-Odds Waterfall */}
          <div className="border border-[#E2E8F0] bg-[#F5F7FA] p-3">
            <div className="mb-2 flex items-center justify-between">
              <div className="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-[#10263F]">
                <BarChart3 className="h-3.5 w-3.5 text-[#15385A]" />
                Bayesian Log-Odds Waterfall (Base {'->'} Quant {'->'} Agents {'->'} Posterior)
              </div>
              <span className="font-mono-num text-[10px] text-[#64748B]">
                L_post = L_0 + sum(w_tier * ln LR)
              </span>
            </div>
            <div className="h-44 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={waterfallChartData} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                  <XAxis dataKey="name" tick={{ fontSize: 10, fill: '#64748B' }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: '#64748B' }} unit="%" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#FFFFFF',
                      borderColor: '#E2E8F0',
                      fontSize: '11px',
                    }}
                    formatter={(val: unknown, _name: unknown, props: { payload?: { delta?: number; logOdds?: number } }) => [
                      `${val}% (delta ${props.payload?.delta && props.payload.delta >= 0 ? '+' : ''}${props.payload?.delta ?? 0}%, logOdds ${props.payload?.logOdds ?? 0})`,
                      'Cumulative Prob',
                    ]}
                  />
                  <ReferenceLine y={50} stroke="#10263F" strokeDasharray="3 3" />
                  <Bar dataKey="prob" radius={[2, 2, 0, 0]}>
                    {waterfallChartData.map((entry, idx) => {
                      const isFinal = idx === waterfallChartData.length - 1;
                      const fill = isFinal
                        ? '#15385A'
                        : entry.delta >= 0
                        ? '#287A68'
                        : '#991B1B';
                      return <Cell key={`cell-${idx}`} fill={fill} />;
                    })}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Chart 2: 1Y Relative Performance vs Nifty 50 */}
          <div className="border border-[#E2E8F0] bg-[#F5F7FA] p-3">
            <div className="mb-1.5 flex items-center justify-between text-[11px]">
              <span className="font-bold uppercase tracking-wider text-[#10263F]">
                1Y Relative Trajectory vs Nifty 50 (Indexed = 100)
              </span>
              <span className="font-mono-num text-[#64748B]">
                1Y Ret: {market.return_1y_pct >= 0 ? '+' : ''}{market.return_1y_pct.toFixed(1)}%
              </span>
            </div>
            <div className="h-36 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={market.sparkline} margin={{ top: 5, right: 8, left: -18, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                  <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#64748B' }} minTickGap={22} />
                  <YAxis domain={['auto', 'auto']} tick={{ fontSize: 10, fill: '#64748B' }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#FFFFFF',
                      borderColor: '#E2E8F0',
                      fontSize: '11px',
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="stock_indexed"
                    name={market.ticker}
                    stroke="#15385A"
                    strokeWidth={2}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="nifty_indexed"
                    name="Nifty 50 (^NSEI)"
                    stroke="#8B5B1B"
                    strokeWidth={1.5}
                    strokeDasharray="4 3"
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* NSE Peer Valuation Comps Table */}
          {market.peers.length > 0 && (
            <div className="border border-[#E2E8F0] bg-white">
              <div className="border-b border-[#E2E8F0] bg-[#F1F5F9] px-3 py-1.5 text-[11px] font-bold uppercase tracking-wider text-[#10263F]">
                Live NSE Sector Peer Benchmarking
              </div>
              <table className="w-full text-left text-xs">
                <thead className="border-b border-[#E2E8F0] bg-[#F5F7FA] text-[10px] uppercase text-[#64748B]">
                  <tr>
                    <th className="px-2.5 py-1.5">Peer</th>
                    <th className="px-2.5 py-1.5 text-right">Price</th>
                    <th className="px-2.5 py-1.5 text-right">P/E</th>
                    <th className="px-2.5 py-1.5 text-right">ROE</th>
                    <th className="px-2.5 py-1.5 text-right">3M Ret</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E2E8F0]">
                  {market.peers.map((p) => (
                    <tr key={p.ticker} className={p.is_target ? 'bg-[#EFF8F3]/50 font-semibold' : ''}>
                      <td className="font-mono-num px-2.5 py-1.5 text-[#10263F]">
                        {p.ticker.replace('.NS', '')} {p.is_target && '(Target)'}
                      </td>
                      <td className="font-mono-num px-2.5 py-1.5 text-right">
                        ₹{p.current_price.toLocaleString('en-IN')}
                      </td>
                      <td className="font-mono-num px-2.5 py-1.5 text-right">
                        {p.pe_ratio ? `${p.pe_ratio.toFixed(1)}x` : 'N/A'}
                      </td>
                      <td className="font-mono-num px-2.5 py-1.5 text-right">
                        {p.roe_pct ? `${p.roe_pct.toFixed(1)}%` : 'N/A'}
                      </td>
                      <td
                        className={`font-mono-num px-2.5 py-1.5 text-right ${
                          p.return_3m_pct >= 0 ? 'text-[#287A68]' : 'text-[#991B1B]'
                        }`}
                      >
                        {p.return_3m_pct >= 0 ? '+' : ''}
                        {p.return_3m_pct.toFixed(1)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </section>
  );
};
