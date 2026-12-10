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
    <header className="border-b border-[#E2E8F0] bg-white">
      <div className="border-b border-[#E2E8F0] bg-[#15385A] px-4 py-1.5 text-[11px] tracking-wide text-[#F5F7FA]">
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
              className="inline-flex items-center gap-1 rounded-[2px] border border-[#E2E8F0] bg-[#F5F7FA] px-2 py-1 text-[11px] font-medium text-[#64748B] hover:border-[#15385A] hover:text-[#10263F]"
            >
              <ArrowLeft className="h-3 w-3" />
              Overview
            </Link>
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-[#287A68]" />
              <span className="font-editorial text-3xl tracking-tight text-[#10263F]">
                Pramaan
              </span>
            </div>
            <span className="hidden border-l border-[#E2E8F0] pl-3 text-[11px] font-semibold uppercase tracking-[0.12em] text-[#64748B] xl:inline">
              Evidence-Locked Indian Equity Research Desk
            </span>
          </div>

          {market && (
            <div className="flex flex-wrap items-center gap-4 border border-[#E2E8F0] bg-[#F5F7FA] px-3 py-1.5">
              <div>
                <div className="text-[10px] font-semibold uppercase tracking-wider text-[#64748B]">
                  {market.ticker}
                </div>
                <div className="font-mono-num flex items-baseline gap-2 text-sm font-semibold text-[#10263F]">
                  <span>₹{market.current_price.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
                  <span className={market.change_pct >= 0 ? 'text-[#287A68]' : 'text-[#991B1B]'}>
                    {market.change_pct >= 0 ? '+' : ''}
                    {market.change_pct.toFixed(2)}%
                  </span>
                </div>
              </div>

              <div className="h-7 w-px bg-[#E2E8F0]" />

              <div>
                <div className="text-[10px] font-semibold uppercase tracking-wider text-[#64748B]">
                  NIFTY 50 (^NSEI)
                </div>
                <div className="font-mono-num flex items-baseline gap-2 text-xs font-medium text-[#10263F]">
                  <span>{market.nifty_price.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
                  <span className={market.nifty_change_pct >= 0 ? 'text-[#287A68]' : 'text-[#991B1B]'}>
                    {market.nifty_change_pct >= 0 ? '+' : ''}
                    {market.nifty_change_pct.toFixed(2)}%
                  </span>
                </div>
              </div>

              <div className="h-7 w-px bg-[#E2E8F0]" />

              <div className="flex items-center gap-1.5">
                <Activity className="h-3.5 w-3.5 text-[#64748B]" />
                <span
                  className={`font-mono-num px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider ${
                    market.freshness === 'LIVE'
                      ? 'bg-[#EFF8F3] text-[#287A68]'
                      : market.freshness === 'SYNTHETIC'
                        ? 'bg-[#FEF2F2] text-[#991B1B] ring-1 ring-[#991B1B]'
                        : 'bg-[#FFFBEB] text-[#8B5B1B]'
                  }`}
                >
                  {market.freshness} | {market.fetched_at_ist}
                </span>
              </div>
            </div>
          )}

          <div className="flex items-center border border-[#E2E8F0] bg-[#F5F7FA] p-0.5">
            <button
              type="button"
              onClick={() => onChangeViewMode('analyst')}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium transition-colors ${
                viewMode === 'analyst'
                  ? 'bg-[#15385A] text-white'
                  : 'text-[#64748B] hover:text-[#10263F]'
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
                  ? 'bg-[#15385A] text-white'
                  : 'text-[#64748B] hover:text-[#10263F]'
              }`}
            >
              <UserCheck className="h-3.5 w-3.5" />
              First-Time Investor
            </button>
          </div>
        </div>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-3 border-t border-[#E2E8F0] pt-2.5">
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="mr-1 text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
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
                      ? 'border-[#15385A] bg-[#15385A] text-white'
                      : 'border-[#E2E8F0] bg-white text-[#10263F] hover:border-[#15385A]'
                  } disabled:opacity-60`}
                >
                  {t.ticker.replace('.NS', '')}
                </button>
              );
            })}
          </div>

          <form onSubmit={handleCustomSubmit} className="flex items-center gap-1.5">
            <div className="relative">
              <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-[#64748B]" />
              <input
                type="text"
                value={customInput}
                onChange={(e) => setCustomInput(e.target.value)}
                placeholder="Any NSE ticker (e.g. SBIN)"
                className="font-mono-num w-52 rounded-[2px] border border-[#E2E8F0] bg-[#F5F7FA] py-1 pl-8 pr-2.5 text-xs text-[#10263F] placeholder:text-[#64748B]/70 focus:border-[#15385A] focus:bg-white focus:outline-none"
              />
            </div>
            <button
              type="submit"
              disabled={loading || !customInput.trim()}
              className="rounded-[2px] bg-[#15385A] px-3 py-1 text-xs font-medium text-white hover:bg-[#0E2B48] disabled:opacity-50"
            >
              Load
            </button>
          </form>
        </div>
      </div>
    </header>
  );
};
