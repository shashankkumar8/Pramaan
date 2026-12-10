import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight, ArrowUpRight, AudioLines, BadgeCheck, BarChart3, BookOpen,
  Boxes, CircleDot, FileCheck2, Fingerprint, GitBranch, Landmark,
  LockKeyhole, ShieldCheck, Sparkles, Workflow,
} from 'lucide-react';
import { getSourceDownloadUrl } from '../api';
import { ComplianceFooter } from '../components/ComplianceFooter';

const capabilities = [
  { icon: Fingerprint, number: '01', title: 'Source-aware evidence', description: 'Review where an event came from, how it was classified, and whether it has enough independent support to influence the analysis.' },
  { icon: FileCheck2, number: '02', title: 'Claim-level verification', description: 'Tie extracted statements to indexed passages and inspect accepted, rejected, or unresolved claims instead of trusting a fluent summary.' },
  { icon: BarChart3, number: '03', title: 'Deterministic quant layer', description: 'Calculate market features and bounded probability updates in Python. The language model does not set portfolio weights or calculate the risk metrics.' },
  { icon: Boxes, number: '04', title: 'Risk scenarios', description: 'Explore correlated return simulations, portfolio concentration, VaR and expected shortfall with the assumptions visible.' },
  { icon: AudioLines, number: '05', title: 'Clear investor explanations', description: 'Switch between analyst and first-time-investor language, including Hindi and Hinglish text-to-speech where supported by the browser.' },
  { icon: GitBranch, number: '06', title: 'Traceable research trail', description: 'Inspect the event inputs, evidence decisions, forecast movement and paper-portfolio actions for the current browser session.' },
];

const steps = [
  { n: '01', title: 'Choose a company', detail: 'Start with a supported NSE ticker and review the available market snapshot.' },
  { n: '02', title: 'Introduce an event', detail: 'Use a sample shock or submit a custom event to test the evidence pipeline.' },
  { n: '03', title: 'Inspect the evidence', detail: 'See accepted material, claim checks, source quorum and quarantined inputs.' },
  { n: '04', title: 'Review the impact', detail: 'Compare the model output and risk simulation; export your own research notes.' },
];

export const LandingPage: React.FC = () => {
  const navigate = useNavigate();
  const quickTickers = ['HDFCBANK.NS', 'RELIANCE.NS', 'TCS.NS', 'INFY.NS'];

  return (
    <div className="min-h-screen bg-[#F5F7FA] text-[#101828]">
      <div className="border-b border-slate-200 bg-[#10263F] px-4 py-2 text-center text-[11px] font-medium tracking-wide text-slate-200">
        RESEARCH & EDUCATION ONLY · VIRTUAL PORTFOLIO · NO REAL-MONEY TRADING
      </div>
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/90 backdrop-blur-xl">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-5 py-4 lg:px-8">
          <Link to="/" className="flex items-center gap-3" aria-label="Pramaan home">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#15385A] text-white shadow-sm"><ShieldCheck className="h-5 w-5" /></span>
            <span><span className="block text-xl font-semibold tracking-tight">Pramaan</span><span className="block text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">Evidence research workbench</span></span>
          </Link>
          <nav className="hidden items-center gap-7 text-sm font-medium text-slate-600 md:flex">
            <a href="#workflow" className="transition hover:text-[#15385A]">Workflow</a>
            <a href="#capabilities" className="transition hover:text-[#15385A]">Capabilities</a>
            <a href="#principles" className="transition hover:text-[#15385A]">Principles</a>
            <Link to="/privacy" className="transition hover:text-[#15385A]">Privacy</Link>
          </nav>
          <div className="flex items-center gap-2">
            <a href={getSourceDownloadUrl()} className="hidden rounded-xl px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-100 sm:inline-flex">Source code</a>
            <Link to="/desk" className="inline-flex items-center gap-2 rounded-xl bg-[#15385A] px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-[#0E2B48]">
              Open workbench <ArrowUpRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </header>

      <main>
        <section className="mx-auto grid max-w-7xl gap-12 px-5 pb-16 pt-16 lg:grid-cols-[1.08fr_.92fr] lg:items-center lg:px-8 lg:pb-24 lg:pt-24">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full border border-[#B8D4C8] bg-[#EFF8F3] px-3 py-1.5 text-xs font-semibold text-[#176348]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#26976E]" /> Built around inspectable evidence
            </div>
            <h1 className="mt-6 max-w-3xl text-5xl font-semibold leading-[1.04] tracking-[-0.045em] text-[#10263F] sm:text-6xl lg:text-[4.35rem]">
              Research you can <span className="font-editorial font-normal italic text-[#287A68]">inspect.</span>
            </h1>
            <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-600">
              Pramaan turns a market-moving event into a research case: source screening, corroboration, claim checks, deterministic quantitative analysis and a transparent paper-risk view.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-3">
              <Link to="/desk" className="inline-flex items-center gap-2 rounded-xl bg-[#15385A] px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-[#15385A]/15 transition hover:-translate-y-0.5 hover:bg-[#0E2B48]">
                Explore the workbench <ArrowRight className="h-4 w-4" />
              </Link>
              <a href="#workflow" className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-700 transition hover:border-slate-400 hover:bg-slate-50">
                See how it works <BookOpen className="h-4 w-4" />
              </a>
            </div>
            <div className="mt-9 flex flex-wrap gap-x-6 gap-y-3 text-xs font-medium text-slate-500">
              <span className="inline-flex items-center gap-2"><BadgeCheck className="h-4 w-4 text-[#287A68]" /> Deterministic calculations</span>
              <span className="inline-flex items-center gap-2"><LockKeyhole className="h-4 w-4 text-[#287A68]" /> Untrusted input screening</span>
              <span className="inline-flex items-center gap-2"><Landmark className="h-4 w-4 text-[#287A68]" /> Indian equity focus</span>
            </div>
          </div>

          <div className="relative">
            <div className="absolute -inset-5 rounded-[2rem] bg-gradient-to-br from-[#D9EAE4] via-[#ECF1F6] to-[#E7E6F3] blur-2xl" />
            <div className="relative overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-[0_24px_80px_-32px_rgba(16,38,63,.28)]">
              <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
                <div><div className="text-xs font-semibold text-[#10263F]">Research case · HDFCBANK.NS</div><div className="mt-1 text-[10px] text-slate-400">Illustrative workflow preview</div></div>
                <span className="rounded-full bg-slate-100 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wide text-slate-500">Case view</span>
              </div>
              <div className="space-y-3 p-5">
                <div className="rounded-2xl border border-slate-200 bg-[#F8FAFC] p-4">
                  <div className="flex items-center gap-2 text-xs font-semibold text-slate-500"><CircleDot className="h-3.5 w-3.5 text-[#287A68]" /> EVENT INPUT</div>
                  <div className="mt-2 text-sm font-semibold text-[#10263F]">Policy-rate announcement</div>
                  <p className="mt-1 text-xs leading-5 text-slate-500">A structured event is assessed against its source and company relevance.</p>
                </div>
                <div className="flex justify-center"><div className="h-5 w-px bg-slate-300" /></div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="rounded-2xl border border-[#D6E9E2] bg-[#F2F9F6] p-4">
                    <div className="flex items-center gap-2 text-[10px] font-bold tracking-wide text-[#287A68]"><ShieldCheck className="h-3.5 w-3.5" /> EVIDENCE GATE</div>
                    <div className="mt-2 text-sm font-semibold text-[#10263F]">Source checks</div>
                    <div className="mt-1 text-xs text-slate-500">Provenance · quorum · claims</div>
                  </div>
                  <div className="rounded-2xl border border-[#DCE5F0] bg-[#F4F7FB] p-4">
                    <div className="flex items-center gap-2 text-[10px] font-bold tracking-wide text-[#365A7D]"><BarChart3 className="h-3.5 w-3.5" /> ANALYSIS</div>
                    <div className="mt-2 text-sm font-semibold text-[#10263F]">Quant model</div>
                    <div className="mt-1 text-xs text-slate-500">Prior · risk · scenarios</div>
                  </div>
                </div>
                <div className="flex justify-center"><div className="h-5 w-px bg-slate-300" /></div>
                <div className="rounded-2xl bg-[#10263F] p-4 text-white">
                  <div className="flex items-center justify-between"><span className="text-xs font-semibold text-slate-200">RESEARCH OUTPUT</span><Workflow className="h-4 w-4 text-[#9DD6C4]" /></div>
                  <div className="mt-2 text-sm font-semibold">A traceable research case</div>
                  <p className="mt-1 text-xs leading-5 text-slate-300">Evidence decisions, model assumptions and risk outputs are shown separately.</p>
                </div>
              </div>
              <div className="border-t border-slate-100 bg-slate-50 px-5 py-3 text-[10px] leading-5 text-slate-500">This diagram is a product workflow illustration, not a live market quote or performance claim.</div>
            </div>
          </div>
        </section>

        <section className="border-y border-slate-200 bg-white">
          <div className="mx-auto flex max-w-7xl flex-col gap-4 px-5 py-6 sm:flex-row sm:items-center sm:justify-between lg:px-8">
            <div><div className="text-xs font-semibold uppercase tracking-[.16em] text-slate-400">Start with a company</div><p className="mt-1 text-sm text-slate-600">Open an analysis workspace for a supported symbol.</p></div>
            <div className="flex flex-wrap gap-2">
              {quickTickers.map((ticker) => <button key={ticker} type="button" onClick={() => navigate(`/desk?ticker=${encodeURIComponent(ticker)}`)} className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-2 text-xs font-semibold text-[#15385A] transition hover:border-[#8AB8A9] hover:bg-[#EFF8F3]">{ticker.replace('.NS','')}</button>)}
            </div>
          </div>
        </section>

        <section id="workflow" className="mx-auto max-w-7xl px-5 py-20 lg:px-8">
          <div className="max-w-2xl"><div className="text-xs font-bold uppercase tracking-[.16em] text-[#287A68]">A repeatable process</div><h2 className="mt-3 text-3xl font-semibold tracking-tight text-[#10263F] sm:text-4xl">From event to evidence-backed case.</h2><p className="mt-4 text-base leading-7 text-slate-600">The workflow is designed to make the reasoning inspectable—not to hide uncertainty behind a single generated answer.</p></div>
          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {steps.map((step) => <article key={step.n} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm shadow-slate-900/[.02]"><div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#EFF8F3] text-xs font-bold text-[#287A68]">{step.n}</div><h3 className="mt-5 text-base font-semibold text-[#10263F]">{step.title}</h3><p className="mt-2 text-sm leading-6 text-slate-500">{step.detail}</p></article>)}
          </div>
        </section>

        <section id="capabilities" className="bg-[#10263F] py-20 text-white">
          <div className="mx-auto max-w-7xl px-5 lg:px-8">
            <div className="max-w-2xl"><div className="text-xs font-bold uppercase tracking-[.16em] text-[#9DD6C4]">What is inside</div><h2 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">Purpose-built engines. One coherent workflow.</h2><p className="mt-4 text-base leading-7 text-slate-300">Pramaan combines deterministic checks with bounded language-model assistance. Each layer has a defined job and a visible output.</p></div>
            <div className="mt-10 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {capabilities.map((cap) => { const Icon = cap.icon; return <article key={cap.number} className="rounded-2xl border border-white/10 bg-white/[.055] p-5 transition hover:-translate-y-0.5 hover:bg-white/[.085]"><div className="flex items-center justify-between"><span className="text-xs font-semibold tracking-widest text-[#9DD6C4]">{cap.number}</span><Icon className="h-5 w-5 text-[#9DD6C4]" /></div><h3 className="mt-5 text-base font-semibold">{cap.title}</h3><p className="mt-2 text-sm leading-6 text-slate-300">{cap.description}</p></article>; })}
            </div>
          </div>
        </section>

        <section id="principles" className="mx-auto grid max-w-7xl gap-10 px-5 py-20 lg:grid-cols-[.8fr_1.2fr] lg:px-8">
          <div><div className="text-xs font-bold uppercase tracking-[.16em] text-[#287A68]">Trust by design</div><h2 className="mt-3 text-3xl font-semibold tracking-tight text-[#10263F]">Clear about what the model can—and cannot—say.</h2><p className="mt-4 text-sm leading-7 text-slate-600">Pramaan is a research prototype. It is built to expose uncertainty and evidence gaps, not to present itself as a regulated terminal or a source of guaranteed returns.</p></div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded-2xl border border-[#D6E9E2] bg-[#F2F9F6] p-5"><h3 className="flex items-center gap-2 text-sm font-semibold text-[#176348]"><BadgeCheck className="h-4 w-4" /> What it does</h3><ul className="mt-3 space-y-2 text-sm leading-6 text-slate-600"><li>• Labels market-data freshness and synthetic fallback states.</li><li>• Separates unverified event inputs from accepted evidence.</li><li>• Computes quant and risk outputs in application code.</li><li>• Keeps paper portfolio and audit state scoped to a browser session.</li></ul></div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5"><h3 className="flex items-center gap-2 text-sm font-semibold text-[#10263F]"><Sparkles className="h-4 w-4" /> What it does not claim</h3><ul className="mt-3 space-y-2 text-sm leading-6 text-slate-600"><li>• No guaranteed forecast accuracy or investment returns.</li><li>• No official exchange feed or institutional data licence.</li><li>• No SEBI registration or investment-advisory status.</li><li>• No permanent storage on ephemeral free hosting.</li></ul></div>
          </div>
        </section>

        <section className="mx-auto max-w-7xl px-5 pb-20 lg:px-8">
          <div className="flex flex-col gap-6 rounded-3xl bg-[#EAF1F5] p-8 sm:flex-row sm:items-center sm:justify-between sm:p-10">
            <div><div className="text-xs font-bold uppercase tracking-[.16em] text-[#287A68]">Ready to investigate?</div><h2 className="mt-2 text-2xl font-semibold tracking-tight text-[#10263F] sm:text-3xl">Open a case. Follow the evidence.</h2><p className="mt-2 max-w-xl text-sm leading-6 text-slate-600">Explore the sample events, challenge an unverified rumour and inspect how the model responds.</p></div>
            <Link to="/desk" className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-[#15385A] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#0E2B48]">Launch Pramaan <ArrowRight className="h-4 w-4" /></Link>
          </div>
        </section>
      </main>
      <ComplianceFooter />
    </div>
  );
};
