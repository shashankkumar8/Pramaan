import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Activity, ArrowLeft, LineChart, Search, ShieldCheck, UserCheck } from 'lucide-react';
import type { MarketSnapshot, TickerOption, ViewMode } from '../types';

interface TickerHeaderProps {
  tickers: TickerOption[];
  selectedTicker: string;
  onSelectTicker: (ticker: string) => void;
  market?: MarketSnapshot | null;
  viewMode: ViewMode;
  onChangeViewMode: (mode: ViewMode) => void;
  loading: boolean;
}

export const TickerHeader: React.FC<TickerHeaderProps> = ({
  tickers,
  selectedTicker,
  onSelectTicker,
  market,
  viewMode,
  onChangeViewMode,
  loading,
}) => {
  const [customInput, setCustomInput] = useState('');

  const handleCustomSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = customInput.trim().toUpperCase();
    if (!cleaned) return;
    onSelectTicker(cleaned.includes('.') || cleaned.startsWith('^') ? cleaned : `${cleaned}.NS`);
    setCustomInput('');
  };

  return (
    <header className="border-b border-[#E2DDD3] bg-white">
      <div className="border-b border-[#E2DDD3] bg-[#0F172A] px-4 py-1.5 text-[11px] tracking-wide text-[#F7F4EE]">
        <div className="mx-auto flex max-w-[1480px] flex-wrap items-center justify-between gap-2">
          <span className="font-medium">
            EDUCATIONAL PAPER PORTFOLIO RESEARCH DESK ONLY. NOT SEBI-REGISTERED INVESTMENT ADVICE. NO REAL MONEY IS TRADED.
          </span>
          <span className="font-mono-num text-[#CBD5E1]">
            NON-WRAPPER BAYESIAN + MONTE CARLO ENGINE | PAPER CAPITAL: INR 10,00,000
          </span>
        </div>
      </div>

      <div className="mx-auto max-w-[1480px] px-4 py-3 sm:px-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <Link
              to="/"
              className="inline-flex items-center gap-1 rounded-[2px] border border-[#E2DDD3] bg-[#F7F4EE] px-2 py-1 text-[11px] font-medium text-[#52504B] hover:border-[#0F172A] hover:text-[#141413]"
            >
              <ArrowLeft className="h-3 w-3" />
              Overview
            </Link>
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-[#14532D]" />
              <span className="font-editorial text-3xl tracking-tight text-[#141413]">
                Pramaan
              </span>
            </div>
            <span className="hidden border-l border-[#E2DDD3] pl-3 text-[11px] font-semibold uppercase tracking-[0.12em] text-[#52504B] xl:inline">
              Evidence-Locked Indian Equity Research Desk
            </span>
          </div>

          {market && (
            <div className="flex flex-wrap items-center gap-4 border border-[#E2DDD3] bg-[#F7F4EE] px-3 py-1.5">
              <div>
                <div className="text-[10px] font-semibold uppercase tracking-wider text-[#52504B]">
                  {market.ticker}
                </div>
                <div className="font-mono-num flex items-baseline gap-2 text-sm font-semibold text-[#141413]">
                  <span>₹{market.current_price.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
                  <span className={market.change_pct >= 0 ? 'text-[#14532D]' : 'text-[#991B1B]'}>
                    {market.change_pct >= 0 ? '+' : ''}
                    {market.change_pct.toFixed(2)}%
                  </span>
                </div>
              </div>

              <div className="h-7 w-px bg-[#E2DDD3]" />

              <div>
                <div className="text-[10px] font-semibold uppercase tracking-wider text-[#52504B]">
                  NIFTY 50 (^NSEI)
                </div>
                <div className="font-mono-num flex items-baseline gap-2 text-xs font-medium text-[#141413]">
                  <span>{market.nifty_price.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
                  <span className={market.nifty_change_pct >= 0 ? 'text-[#14532D]' : 'text-[#991B1B]'}>
                    {market.nifty_change_pct >= 0 ? '+' : ''}
                    {market.nifty_change_pct.toFixed(2)}%
                  </span>
                </div>
              </div>

              <div className="h-7 w-px bg-[#E2DDD3]" />

              <div className="flex items-center gap-1.5">
                <Activity className="h-3.5 w-3.5 text-[#52504B]" />
                <span
                  className={`font-mono-num px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider ${
                    market.freshness === 'LIVE'
                      ? 'bg-[#ECFDF5] text-[#14532D]'
                      : 'bg-[#FFFBEB] text-[#92400E]'
                  }`}
                >
                  {market.freshness} | {market.fetched_at_ist}
                </span>
              </div>
            </div>
          )}

          <div className="flex items-center border border-[#E2DDD3] bg-[#F7F4EE] p-0.5">
            <button
              type="button"
              onClick={() => onChangeViewMode('analyst')}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium transition-colors ${
                viewMode === 'analyst'
                  ? 'bg-[#0F172A] text-white'
                  : 'text-[#52504B] hover:text-[#141413]'
              }`}
            >
              <LineChart className="h-3.5 w-3.5" />
              Analyst View
            </button>
            <button
              type="button"
              onClick={() => onChangeViewMode('retail')}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium transition-colors ${
                viewMode === 'retail'
                  ? 'bg-[#0F172A] text-white'
                  : 'text-[#52504B] hover:text-[#141413]'
              }`}
            >
              <UserCheck className="h-3.5 w-3.5" />
              First-Time Investor
            </button>
          </div>
        </div>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-3 border-t border-[#E2DDD3] pt-2.5">
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="mr-1 text-[11px] font-semibold uppercase tracking-wider text-[#52504B]">
              NSE Desk:
            </span>
            {tickers.map((t) => {
              const active = t.ticker === selectedTicker;
              return (
                <button
                  key={t.ticker}
                  type="button"
                  disabled={loading}
                  onClick={() => onSelectTicker(t.ticker)}
                  className={`font-mono-num rounded-[2px] border px-2.5 py-1 text-xs font-medium transition-colors ${
                    active
                      ? 'border-[#0F172A] bg-[#0F172A] text-white'
                      : 'border-[#E2DDD3] bg-white text-[#141413] hover:border-[#0F172A]'
                  } disabled:opacity-60`}
                >
                  {t.ticker.replace('.NS', '')}
                </button>
              );
            })}
          </div>

          <form onSubmit={handleCustomSubmit} className="flex items-center gap-1.5">
            <div className="relative">
              <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-[#52504B]" />
              <input
                type="text"
                value={customInput}
                onChange={(e) => setCustomInput(e.target.value)}
                placeholder="Any NSE ticker (e.g. SBIN)"
                className="font-mono-num w-52 rounded-[2px] border border-[#E2DDD3] bg-[#F7F4EE] py-1 pl-8 pr-2.5 text-xs text-[#141413] placeholder:text-[#52504B]/70 focus:border-[#0F172A] focus:bg-white focus:outline-none"
              />
            </div>
            <button
              type="submit"
              disabled={loading || !customInput.trim()}
              className="rounded-[2px] bg-[#0F172A] px-3 py-1 text-xs font-medium text-white hover:bg-[#1E293B] disabled:opacity-50"
            >
              Load
            </button>
          </form>
        </div>
      </div>
    </header>
  );
};
