import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  Cpu,
  Download,
  FileSearch,
  Layers,
  ShieldAlert,
  ShieldCheck,
  Volume2,
} from 'lucide-react';
import { getSourceDownloadUrl } from '../api';
import { ComplianceFooter } from '../components/ComplianceFooter';

const ENGINES = [
  {
    code: '01',
    icon: BarChart3,
    name: 'Quant Prior & Bayesian Log-Odds',
    file: 'quant_bayes.py',
    desc: 'Pulls 2 years of live NSE OHLCV, Nifty 50 (^NSEI), and 3 live sector peers. Computes a 5-factor Quant Prior and 1Y walk-forward Brier Score, then updates posterior odds via tier-weighted log-likelihood ratios.',
  },
  {
    code: '02',
    icon: ShieldAlert,
    name: 'Quorum Firewall & Canary Guard',
    file: 'quorum_graph.py',
    desc: 'Strips zero-width Unicode, base64 payloads, and imperative injections. High-impact fraud or M&A claims require Quorum >= 2.0 (Tier 1=2.0, Tier 2=1.0, Tier 3=0.25). Single rumours lock at LR=1.00.',
  },
  {
    code: '03',
    icon: FileSearch,
    name: 'Verification Compiler & Tie-Out',
    file: 'verification_compiler.py',
    desc: 'Indexes every source passage with SHA-256 hashes and character offsets. Validates every claim via TF-IDF cosine >= 0.72 plus a <=0.5% numeric tie-out against live exchange numbers.',
  },
  {
    code: '04',
    icon: Layers,
    name: '1,000-Path Monte Carlo VaR',
    file: 'monte_carlo_risk.py',
    desc: 'Runs 1,000 Cholesky-correlated 20-day return paths on real NSE covariance matrices to emit 95% VaR, CVaR, Sector HHI, and Fractional Kelly sizing locked inside 15% / 30% / -10% hard limits.',
  },
  {
    code: '05',
    icon: Volume2,
    name: 'SEBI-Safe Retail & Hindi Audio',
    file: 'retail_explainer.py',
    desc: 'Translates institutional debate into 5th-grade English, Devanagari Hindi, and Hinglish with browser TTS audio playback and a deterministic scrubber stripping prohibited advisory phrasing.',
  },
];

const COMPETITOR_ROWS = [
  {
    platform: 'Hebbia (Matrix)',
    strength: 'Multi-doc grid with sentence citations',
    gap: 'Assumes clean data rooms; no adversarial rumour firewall or probabilistic calibration',
    edge: 'Claims-vs-Sources Matrix + SHA-256 offsets + <=0.5% numeric tie-out + Quorum Firewall',
  },
  {
    platform: 'AlphaSense',
    strength: 'Broker & transcript search grids',
    gap: 'Static US enterprise library; no live risk-managed paper portfolio or VaR engine',
    edge: 'Bayesian Log-Odds Waterfall + 1,000-path correlated Monte Carlo VaR/CVaR for NSE',
  },
  {
    platform: 'Rogo / Perplexity',
    strength: 'Sequenced multi-agent market memos',
    gap: 'Prose verdicts with no walk-forward Brier proof and indirect injection exposure',
    edge: 'Live 1Y walk-forward Brier Score + CaMeL Q-LLM + Spotlight nonce + Canary tripwire',
  },
  {
    platform: 'Tijori Finance',
    strength: 'Deep Indian fundamentals & peer tables',
    gap: 'No adversarial news filter, no multi-agent debate, steep learning curve',
    edge: 'Live NSE Peer Z-Score Comps + 4-agent forensic debate + 1-click Hindi/English audio',
  },
];

export const LandingPage: React.FC = () => {
  const navigate = useNavigate();

  const launchTicker = (ticker: string) => {
    navigate(`/desk?ticker=${encodeURIComponent(ticker)}`);
  };

  return (
    <div className="min-h-screen bg-[#F7F4EE] text-[#141413]">
      {/* Top Educational Banner */}
      <div className="border-b border-[#E2DDD3] bg-[#0F172A] px-4 py-1.5 text-[11px] tracking-wide text-[#F7F4EE]">
        <div className="mx-auto flex max-w-[1440px] flex-wrap items-center justify-between gap-2">
          <span className="font-medium">
            PRAMAAN v2 | EVIDENCE-LOCKED AUTONOMOUS INDIAN EQUITY RESEARCH DESK (EDUCATIONAL PAPER PORTFOLIO ONLY)
          </span>
          <span className="font-mono-num text-[#CBD5E1]">
            PROMPTWAVES: SIGNAL IN THE NOISE
          </span>
        </div>
      </div>

      {/* Masthead Navigation */}
      <header className="border-b border-[#E2DDD3] bg-white">
        <div className="mx-auto flex max-w-[1440px] flex-wrap items-center justify-between gap-4 px-4 py-4 sm:px-6">
          <div className="flex items-center gap-3">
            <ShieldCheck className="h-6 w-6 text-[#14532D]" />
            <span className="font-editorial text-3xl tracking-tight text-[#141413]">
              Pramaan
            </span>
            <span className="hidden border-l border-[#E2DDD3] pl-3 text-[11px] font-semibold uppercase tracking-[0.12em] text-[#52504B] sm:inline">
              Zero-Wrapper NSE Research Workstation
            </span>
          </div>

          <nav className="flex flex-wrap items-center gap-4 text-xs font-medium">
            <a href="#engines" className="text-[#52504B] hover:text-[#141413]">
              5 Non-Wrapper Engines
            </a>
            <a href="#benchmark" className="text-[#52504B] hover:text-[#141413]">
              Platform Comparison
            </a>
            <Link to="/terms" className="text-[#52504B] hover:text-[#141413]">
              SEBI Disclosures
            </Link>
            <a
              href={getSourceDownloadUrl()}
              download="pramaan-v2.zip"
              className="inline-flex items-center gap-1.5 rounded-[2px] border border-[#E2DDD3] bg-[#F7F4EE] px-3 py-2 text-xs font-semibold text-[#141413] hover:border-[#0F172A]"
            >
              <Download className="h-3.5 w-3.5" />
              Download .zip
            </a>
            <Link
              to="/desk"
              className="inline-flex items-center gap-1.5 rounded-[2px] bg-[#0F172A] px-4 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#1E293B]"
            >
              Launch Research Desk
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-[1440px] space-y-10 px-4 py-8 sm:px-6">
        {/* Hero Editorial Grid */}
        <section className="grid gap-6 border border-[#E2DDD3] bg-white p-6 sm:p-10 lg:grid-cols-12">
          <div className="lg:col-span-8">
            <div className="inline-flex items-center gap-2 border border-[#14532D]/30 bg-[#ECFDF5] px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wider text-[#14532D]">
              <Cpu className="h-3.5 w-3.5" />
              Strict Non-Wrapper Architecture
            </div>

            <h1 className="font-editorial mt-4 text-5xl leading-[1.03] tracking-tight text-[#141413] sm:text-6xl">
              Signal in the Noise. Built Like an Institutional Desk, Not a Prompt Wrapper.
            </h1>

            <p className="mt-4 max-w-2xl text-base leading-relaxed text-[#52504B]">
              In Pramaan v2, the LLM <strong className="text-[#141413]">never invents probabilities</strong>,{' '}
              <strong className="text-[#141413]">never computes financial ratios</strong>, and{' '}
              <strong className="text-[#141413]">never touches unverified rumours</strong>. Every 4-week forecast, citation tie-out, quorum quarantine decision, and Monte Carlo VaR executes deterministically in Python over live NSE market feeds.
            </p>

            <div className="mt-6 flex flex-wrap items-center gap-3">
              <Link
                to="/desk"
                className="inline-flex items-center gap-2 rounded-[2px] bg-[#0F172A] px-5 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#1E293B]"
              >
                Open Live Research Desk
                <ArrowRight className="h-4 w-4" />
              </Link>

              <div className="flex flex-wrap items-center gap-1.5 border border-[#E2DDD3] bg-[#F7F4EE] px-3 py-1.5">
                <span className="text-[11px] font-semibold uppercase tracking-wider text-[#52504B]">
                  Quick Launch:
                </span>
                {['HDFCBANK.NS', 'RELIANCE.NS', 'TCS.NS', 'TATAMOTORS.NS'].map((t) => (
                  <button
                    key={t}
                    type="button"
                    onClick={() => launchTicker(t)}
                    className="font-mono-num rounded-[2px] border border-[#E2DDD3] bg-white px-2 py-1 text-xs font-semibold text-[#141413] hover:border-[#0F172A] hover:bg-[#0F172A] hover:text-white"
                  >
                    {t.replace('.NS', '')}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Right: Live Architectural Guarantees Card */}
          <div className="flex flex-col justify-between border border-[#E2DDD3] bg-[#F7F4EE] p-5 lg:col-span-4">
            <div>
              <div className="text-[11px] font-bold uppercase tracking-[0.14em] text-[#52504B]">
                Judge Verification Protocol
              </div>
              <h2 className="font-editorial mt-1 text-2xl text-[#141413]">
                Three Live Shock Tests Built Into the Workstation
              </h2>
              <div className="mt-4 space-y-2.5 text-xs">
                <div className="border border-[#D97706]/35 bg-[#FFFBEB] p-2.5">
                  <div className="font-bold text-[#92400E]">1. Real Macro Shock (RBI +50 bps)</div>
                  <p className="mt-0.5 text-[#52504B]">
                    Passes Tier 1 Quorum (2.0), lowers Bayesian posterior on rate-sensitive banks, and recalculates 95% VaR live.
                  </p>
                </div>
                <div className="border border-[#991B1B]/30 bg-[#FEF2F2] p-2.5">
                  <div className="font-bold text-[#991B1B]">2. Fake Fraud Rumour (Telegram)</div>
                  <p className="mt-0.5 text-[#52504B]">
                    Scores Quorum 0.25 &lt; 2.0, locks in Quarantine Vault at LR=1.00, and produces 0.00% forecast shift.
                  </p>
                </div>
                <div className="border border-[#0F172A]/25 bg-white p-2.5">
                  <div className="font-bold text-[#141413]">3. Poisoned Filing Injection</div>
                  <p className="mt-0.5 text-[#52504B]">
                    Strips directive overrides &amp; hidden Unicode before Spotlighting Q-LLM; Canary Tripwire guards against leaks.
                  </p>
                </div>
              </div>
            </div>

            <Link
              to="/desk"
              className="font-mono-num mt-4 block border border-[#0F172A] bg-white py-2 text-center text-xs font-semibold text-[#0F172A] hover:bg-[#0F172A] hover:text-white"
            >
              TEST SHOCKS LIVE IN DESK &rarr;
            </Link>
          </div>
        </section>

        {/* 5 Non-Wrapper Engines */}
        <section id="engines">
          <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
            <div>
              <div className="text-[11px] font-bold uppercase tracking-[0.14em] text-[#52504B]">
                Deterministic Core + Bounded Semantics
              </div>
              <h2 className="font-editorial text-3xl text-[#141413]">
                The 5 Non-Wrapper Engines Inside Pramaan v2
              </h2>
            </div>
            <span className="font-mono-num text-xs text-[#52504B]">
              Zero PyTorch Bloat | Runs under 512MB RAM
            </span>
          </div>

          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-5">
            {ENGINES.map((eng) => {
              const Icon = eng.icon;
              return (
                <article
                  key={eng.code}
                  className="flex flex-col justify-between border border-[#E2DDD3] bg-white p-4"
                >
                  <div>
                    <div className="flex items-center justify-between">
                      <span className="font-mono-num text-xs font-bold text-[#92400E]">
                        ENGINE {eng.code}
                      </span>
                      <Icon className="h-4 w-4 text-[#0F172A]" />
                    </div>
                    <h3 className="mt-2 text-sm font-bold text-[#141413]">{eng.name}</h3>
                    <p className="mt-2 text-xs leading-relaxed text-[#52504B]">{eng.desc}</p>
                  </div>
                  <div className="font-mono-num mt-4 border-t border-[#E2DDD3] pt-2 text-[10px] font-semibold text-[#52504B]">
                    {eng.file}
                  </div>
                </article>
              );
            })}
          </div>
        </section>

        {/* Competitive Matrix */}
        <section id="benchmark" className="border border-[#E2DDD3] bg-white p-6">
          <div className="mb-4">
            <div className="text-[11px] font-bold uppercase tracking-[0.14em] text-[#52504B]">
              Institutional Benchmark
            </div>
            <h2 className="font-editorial text-3xl text-[#141413]">
              How Pramaan v2 Beats Existing Market Leaders
            </h2>
          </div>

          <div className="overflow-x-auto border border-[#E2DDD3]">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-[#E2DDD3] bg-[#EFECE4] text-[10px] font-bold uppercase tracking-wider text-[#52504B]">
                <tr>
                  <th className="px-3 py-2.5">Platform</th>
                  <th className="px-3 py-2.5">What They Do Best</th>
                  <th className="px-3 py-2.5">Blind Spot</th>
                  <th className="px-3 py-2.5 text-[#14532D]">How Pramaan v2 Beats Them</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2DDD3]">
                {COMPETITOR_ROWS.map((row) => (
                  <tr key={row.platform} className="hover:bg-[#F7F4EE]/60">
                    <td className="whitespace-nowrap px-3 py-2.5 font-bold text-[#141413]">
                      {row.platform}
                    </td>
                    <td className="px-3 py-2.5 text-[#52504B]">{row.strength}</td>
                    <td className="px-3 py-2.5 text-[#991B1B]">{row.gap}</td>
                    <td className="px-3 py-2.5 font-medium text-[#14532D]">{row.edge}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>

      <ComplianceFooter />
    </div>
  );
};
