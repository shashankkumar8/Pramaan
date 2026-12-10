import React, { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { fetchPresets, resetPaperPortfolio, runAnalysis, runShock } from '../api';
import { BayesianForecastCard } from '../components/BayesianForecastCard';
import { BeforeAfterDiffBar } from '../components/BeforeAfterDiffBar';
import { ComplianceFooter } from '../components/ComplianceFooter';
import { DebateDeskPanel } from '../components/DebateDeskPanel';
import { EvidenceMatrix } from '../components/EvidenceMatrix';
import { MonteCarloRiskPanel } from '../components/MonteCarloRiskPanel';
import { RetailExplainerPanel } from '../components/RetailExplainerPanel';
import { SecurityFirewallLog } from '../components/SecurityFirewallLog';
import { ShockControlPanel } from '../components/ShockControlPanel';
import { TickerHeader } from '../components/TickerHeader';
import type {
  AnalyzeResponse,
  Citation,
  MarketShockInput,
  ShockPreset,
  TickerOption,
  ViewMode,
} from '../types';

const DEFAULT_TICKERS: TickerOption[] = [
  { ticker: 'HDFCBANK.NS', name: 'HDFC Bank Ltd.', sector: 'Financial Services' },
  { ticker: 'RELIANCE.NS', name: 'Reliance Industries Ltd.', sector: 'Energy & Telecom' },
  { ticker: 'TCS.NS', name: 'Tata Consultancy Services Ltd.', sector: 'Information Technology' },
  { ticker: 'INFY.NS', name: 'Infosys Ltd.', sector: 'Information Technology' },
  { ticker: 'TATAMOTORS.NS', name: 'Tata Motors Ltd.', sector: 'Automobile' },
  { ticker: 'ICICIBANK.NS', name: 'ICICI Bank Ltd.', sector: 'Financial Services' },
  { ticker: 'ITC.NS', name: 'ITC Ltd.', sector: 'Consumer Defensive' },
];

export const ResearchDesk: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialTicker = searchParams.get('ticker') || 'HDFCBANK.NS';

  const [tickers, setTickers] = useState<TickerOption[]>(DEFAULT_TICKERS);
  const [presets, setPresets] = useState<ShockPreset[]>([]);
  const [selectedTicker, setSelectedTicker] = useState<string>(initialTicker);
  const [queuedShocks, setQueuedShocks] = useState<MarketShockInput[]>([]);
  const [viewMode, setViewMode] = useState<ViewMode>('analyst');
  const [data, setData] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [highlightedCitation, setHighlightedCitation] = useState<Citation | null>(null);

  const executeRun = useCallback(
    async (
      tickerToRun: string,
      shocksToRun: MarketShockInput[],
      opts?: {
        useShockEndpoint?: boolean;
        executeTrade?: boolean;
        prevProb?: number | null;
        prevDir?: AnalyzeResponse['verdict']['direction'] | null;
        prevVar?: number | null;
      }
    ) => {
      setLoading(true);
      setError(null);
      try {
        const caller = opts?.useShockEndpoint ? runShock : runAnalysis;
        const res = await caller({
          ticker: tickerToRun,
          shocks: shocksToRun,
          execute_paper_trade: opts?.executeTrade ?? false,
          previous_probability_pct: opts?.prevProb ?? null,
          previous_direction: opts?.prevDir ?? null,
          previous_var_95_pct: opts?.prevVar ?? null,
        });
        setData(res);
        setSelectedTicker(res.ticker);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to execute research desk pipeline');
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    let mounted = true;
    fetchPresets()
      .then((res) => {
        if (!mounted) return;
        if (res.tickers?.length) setTickers(res.tickers);
        if (res.shock_presets?.length) setPresets(res.shock_presets);
      })
      .catch(() => {});
    executeRun(initialTicker, []);
    return () => {
      mounted = false;
    };
  }, [executeRun, initialTicker]);

  const handleSelectTicker = (ticker: string) => {
    setQueuedShocks([]);
    setHighlightedCitation(null);
    setSearchParams({ ticker });
    executeRun(ticker, []);
  };

  const handleAddShock = (shock: MarketShockInput, autoRun = true) => {
    const nextShocks = [...queuedShocks, shock];
    setQueuedShocks(nextShocks);
    if (autoRun) {
      executeRun(selectedTicker, nextShocks, {
        useShockEndpoint: true,
        prevProb: data?.verdict.probability_pct ?? null,
        prevDir: data?.verdict.direction ?? null,
        prevVar: data?.portfolio.var_95_pct ?? null,
      });
    }
  };

  const handleRemoveShock = (idx: number) => {
    const nextShocks = queuedShocks.filter((_, i) => i !== idx);
    setQueuedShocks(nextShocks);
    executeRun(selectedTicker, nextShocks, {
      useShockEndpoint: nextShocks.length > 0,
      prevProb: data?.verdict.probability_pct ?? null,
      prevDir: data?.verdict.direction ?? null,
      prevVar: data?.portfolio.var_95_pct ?? null,
    });
  };

  const handleClearShocks = () => {
    setQueuedShocks([]);
    executeRun(selectedTicker, []);
  };

  const handleReRunDesk = () => {
    executeRun(selectedTicker, queuedShocks, {
      useShockEndpoint: queuedShocks.length > 0,
      prevProb: queuedShocks.length ? data?.verdict.probability_pct ?? null : null,
      prevDir: queuedShocks.length ? data?.verdict.direction ?? null : null,
      prevVar: queuedShocks.length ? data?.portfolio.var_95_pct ?? null : null,
    });
  };

  const handleExecutePaperTrade = () => {
    executeRun(selectedTicker, queuedShocks, { executeTrade: true });
  };

  const handleResetPortfolio = async () => {
    setLoading(true);
    try {
      await resetPaperPortfolio();
      await executeRun(selectedTicker, queuedShocks);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F5F7FA] text-[#10263F]">
      <TickerHeader
        tickers={tickers}
        selectedTicker={selectedTicker}
        onSelectTicker={handleSelectTicker}
        market={data?.market}
        viewMode={viewMode}
        onChangeViewMode={setViewMode}
        loading={loading}
      />

      <main className="mx-auto max-w-[1480px] space-y-5 px-4 py-6 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-start gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3 text-xs leading-5 text-slate-500 shadow-sm shadow-slate-900/[.02]">
          <span className="mt-0.5 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-lg bg-[#EFF8F3] text-[#287A68]">◈</span>
          <p><strong className="text-[#10263F]">Private browser demo state.</strong> Your virtual portfolio and audit trail are scoped to this browser session, not a personal account. The hosted free tier may clear stored state after a restart or redeploy.</p>
        </div>
        {data?.market?.freshness === 'SYNTHETIC' && (
          <div role="alert" className="border border-[#991B1B] bg-[#FEF2F2] px-4 py-3 text-sm text-[#7F1D1D]">
            <strong>Synthetic demo data.</strong> The live NSE feed was unreachable, so prices below are simulated
            and fundamentals are illustrative. Do not read these forecasts as market views.
          </div>
        )}
        <ShockControlPanel
          presets={presets}
          queuedShocks={queuedShocks}
          onAddShock={handleAddShock}
          onRemoveShock={handleRemoveShock}
          onClearShocks={handleClearShocks}
          onReRunDesk={handleReRunDesk}
          loading={loading}
          timings={data?.pipeline_timings || []}
        />

        <BeforeAfterDiffBar runDelta={data?.run_delta} />

        {error && (
          <div className="border border-[#991B1B]/40 bg-[#FEF2F2] px-4 py-3 text-xs font-medium text-[#991B1B]">
            Desk Error: {error}
          </div>
        )}

        {!data && loading && (
          <div className="border border-[#E2E8F0] bg-white p-12 text-center">
            <div className="font-editorial text-3xl text-[#10263F]">
              Building your research case…
            </div>
            <p className="mt-1.5 text-xs text-[#64748B]">
              Checking available market data, screening event evidence, and calculating the quantitative risk view.
            </p>
          </div>
        )}

        {data && (
          <>
            {viewMode === 'retail' ? (
              <>
                <RetailExplainerPanel
                  explanation={data.retail_explanation}
                  companyName={data.market.company_name}
                  expanded
                />
                <BayesianForecastCard
                  market={data.market}
                  verdict={data.verdict}
                  onCitationClick={(c) => setHighlightedCitation(c)}
                />
                <MonteCarloRiskPanel
                  portfolio={data.portfolio}
                  onExecutePaperTrade={handleExecutePaperTrade}
                  onResetPortfolio={handleResetPortfolio}
                  loading={loading}
                />
                <SecurityFirewallLog
                  quarantinedItems={data.quarantined_items}
                  qllmExtractions={data.qllm_extractions}
                  telemetry={data.telemetry}
                />
              </>
            ) : (
              <>
                <BayesianForecastCard
                  market={data.market}
                  verdict={data.verdict}
                  onCitationClick={(c) => setHighlightedCitation(c)}
                />
                <DebateDeskPanel
                  debate={data.debate}
                  verdict={data.verdict}
                  verificationStats={data.telemetry.verification_stats}
                  onCitationClick={(c) => setHighlightedCitation(c)}
                />
                <div className="grid gap-5 xl:grid-cols-12">
                  <div className="xl:col-span-6">
                    <EvidenceMatrix
                      matrix={data.evidence_matrix}
                      acceptedDocs={data.accepted_evidence}
                      highlightedCitation={highlightedCitation}
                      onCitationClick={(c) => setHighlightedCitation(c)}
                    />
                  </div>
                  <div className="xl:col-span-6">
                    <SecurityFirewallLog
                      quarantinedItems={data.quarantined_items}
                      qllmExtractions={data.qllm_extractions}
                      telemetry={data.telemetry}
                    />
                  </div>
                </div>
                <MonteCarloRiskPanel
                  portfolio={data.portfolio}
                  onExecutePaperTrade={handleExecutePaperTrade}
                  onResetPortfolio={handleResetPortfolio}
                  loading={loading}
                />
                <RetailExplainerPanel
                  explanation={data.retail_explanation}
                  companyName={data.market.company_name}
                />
              </>
            )}
          </>
        )}
      </main>

      <ComplianceFooter telemetry={data?.telemetry} runId={data?.run_id} />
    </div>
  );
};
