import React from 'react';
import { Link } from 'react-router-dom';

export const TermsPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#F7F4EE] text-[#141413]">
      <div className="mx-auto max-w-3xl px-6 py-10">
        <div className="flex items-center gap-4">
          <Link to="/" className="font-mono-num text-xs font-semibold text-[#0F172A] underline">
            &larr; Overview
          </Link>
          <Link to="/desk" className="font-mono-num text-xs font-semibold text-[#0F172A] underline">
            Open Research Desk
          </Link>
        </div>
        <div className="mt-6 border border-[#E2DDD3] bg-white p-8">
          <h1 className="font-editorial text-4xl text-[#141413]">
            Terms of Use &amp; Regulatory Disclosures
          </h1>
          <p className="mt-2 text-xs text-[#52504B]">
            Pramaan Evidence-Locked Equity Research Desk | Educational &amp; Paper-Trading Only
          </p>

          <div className="mt-6 space-y-4 text-sm leading-relaxed text-[#141413]">
            <div className="border border-[#92400E]/30 bg-[#FFFBEB] p-4 text-xs text-[#92400E]">
              <strong>SEBI Educational Disclaimer:</strong> Pramaan is NOT registered with the Securities and Exchange Board of India (SEBI) as a Research Analyst or Investment Adviser. Outputs represent experimental probabilistic forecasts on virtual paper capital (INR 10,00,000) and must not be construed as investment advice or solicitation to buy or sell securities.
            </div>
            <h2 className="text-sm font-bold uppercase tracking-wider text-[#52504B]">
              1. Market Data Attribution
            </h2>
            <p>
              Quantitative OHLCV series, fundamentals, and benchmark data (`^NSEI` and `.NS` equities) are retrieved via `yfinance` and public financial RSS feeds for educational research purposes. Cached snapshots are explicitly labeled when upstream endpoints rate-limit or time out.
            </p>
            <h2 className="text-sm font-bold uppercase tracking-wider text-[#52504B]">
              2. Risk &amp; Model Limitations
            </h2>
            <p>
              Probabilities are bounded between 15% and 85% to reflect market uncertainty. Past volatility, beta, and stress-test scenarios are mathematical simulations and do not protect against unforeseen market gaps or capital loss in live investing.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
