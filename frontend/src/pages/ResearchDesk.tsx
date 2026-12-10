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
    <div className="min-h-screen bg-[#F7F4EE] text-[#141413]">
      <TickerHeader
        tickers={tickers}
        selectedTicker={selectedTicker}
        onSelectTicker={handleSelectTicker}
        market={data?.market}
        viewMode={viewMode}
        onChangeViewMode={setViewMode}
        loading={loading}
      />

      <main className="mx-auto max-w-[1480px] space-y-5 px-4 py-5 sm:px-6">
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
          <div className="border border-[#E2DDD3] bg-white p-12 text-center">
            <div className="font-editorial text-3xl text-[#141413]">
              Running Pramaan v2 Non-Wrapper Pipeline...
            </div>
            <p className="mt-1.5 text-xs text-[#52504B]">
              Fetching 2Y live NSE + sector peer series, computing Walk-Forward Brier calibration, running Quorum Firewall, and simulating 1,000 Monte Carlo VaR paths.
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
