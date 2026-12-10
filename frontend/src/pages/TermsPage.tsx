import React from 'react';
import { Link } from 'react-router-dom';

export const TermsPage: React.FC = () => (
  <div className="min-h-screen bg-[#F5F7FA] px-5 py-12 text-[#10263F]">
    <div className="mx-auto max-w-3xl">
      <div className="flex items-center justify-between"><Link to="/" className="text-sm font-semibold text-[#287A68]">← Pramaan home</Link><Link to="/desk" className="text-sm font-semibold text-[#287A68]">Open workbench →</Link></div>
      <article className="mt-8 rounded-3xl border border-slate-200 bg-white p-7 shadow-sm sm:p-10">
        <p className="text-xs font-bold uppercase tracking-[.16em] text-[#287A68]">Use responsibly</p>
        <h1 className="mt-3 text-3xl font-semibold tracking-tight">Terms & research disclosures</h1>
        <div className="mt-7 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm leading-6 text-amber-900"><strong>Educational prototype only.</strong> Pramaan is not registered with SEBI as a Research Analyst or Investment Adviser. Its outputs are not investment advice, a recommendation, a solicitation, or an offer to buy or sell securities.</div>
        <div className="mt-7 space-y-6 text-sm leading-7 text-slate-600">
          <section><h2 className="font-semibold text-[#10263F]">Market data</h2><p>Market prices, fundamentals and news are drawn from publicly accessible sources and unofficial interfaces such as yfinance and RSS feeds. Availability, accuracy, timestamps, corporate-action handling and licensing may differ from official exchange or vendor feeds. Always verify material information with primary sources.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">Model and simulation limits</h2><p>Forecasts and scenario outputs depend on model assumptions, source classification, data availability and parameter choices. A simulated path is not a prediction of a future price. Historical calibration diagnostics do not establish investment skill or profitability. Outputs can be wrong, stale or incomplete.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">No execution or brokerage connectivity</h2><p>The portfolio is virtual and intended for demonstration. Pramaan does not place orders, access brokerage accounts, custody assets or connect to a real-money trading account.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">Acceptable use</h2><p>Do not upload personal data, confidential customer records, unpublished financial information or any material that you are not authorised to share. Do not rely on this prototype for investment, legal, tax or regulatory decisions.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">Availability</h2><p>The service is provided as-is for demonstration. Data providers may throttle requests, and hosted free-tier storage may reset. No service-level or retention guarantee is made.</p></section>
        </div>
      </article>
    </div>
  </div>
);
