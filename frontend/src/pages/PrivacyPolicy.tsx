import React from 'react';
import { Link } from 'react-router-dom';

export const PrivacyPolicy: React.FC = () => (
  <div className="min-h-screen bg-[#F5F7FA] px-5 py-12 text-[#10263F]">
    <div className="mx-auto max-w-3xl">
      <div className="flex items-center justify-between"><Link to="/" className="text-sm font-semibold text-[#287A68]">← Pramaan home</Link><Link to="/desk" className="text-sm font-semibold text-[#287A68]">Open workbench →</Link></div>
      <article className="mt-8 rounded-3xl border border-slate-200 bg-white p-7 shadow-sm sm:p-10">
        <p className="text-xs font-bold uppercase tracking-[.16em] text-[#287A68]">Transparency</p>
        <h1 className="mt-3 text-3xl font-semibold tracking-tight">Privacy policy</h1>
        <p className="mt-2 text-xs text-slate-400">Effective 10 December 2026 · Pramaan research prototype</p>
        <div className="mt-8 space-y-6 text-sm leading-7 text-slate-600">
          <section><h2 className="font-semibold text-[#10263F]">What Pramaan collects</h2><p>Pramaan does not ask for a name, email address, PAN, Aadhaar, brokerage login or payment details. The browser creates a random session identifier used to separate the educational paper portfolio and audit log for that browser session. It is a session-isolation mechanism, not an account login or identity-verification system.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">Research inputs and external providers</h2><p>Ticker selections, sample events and custom text submitted for analysis are processed by the application. Depending on deployment configuration, source text or structured extracts may be sent to the selected language-model provider for bounded extraction or synthesis. Do not submit personal, confidential, client or material non-public information.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">Browser storage and retention</h2><p>The opaque session identifier is held in session storage and may also be set as an HTTP-only cookie for direct API clients. Paper positions and audit events are stored in a session-specific SQLite database on the application host. The demo limits retained session files, and free hosting may use ephemeral storage that can be cleared on restart or redeploy. This prototype does not promise durable retention.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">Audio playback</h2><p>Hindi and English speech playback uses the browser's built-in speech synthesis when available. Pramaan does not request microphone access or record speech.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">Data-source caveat</h2><p>Market data is retrieved through public/unofficial data interfaces and may be delayed, incomplete, rate-limited or simulated when upstream data is unavailable. The application displays a freshness label and should not be used as a trading or compliance system.</p></section>
          <section><h2 className="font-semibold text-[#10263F]">Contact and changes</h2><p>This is a competition prototype. No dedicated privacy-request or account-deletion workflow is provided. Avoid entering information that requires confidentiality or a deletion guarantee.</p></section>
        </div>
        <div className="mt-8 rounded-2xl bg-slate-50 p-4 text-xs leading-6 text-slate-500">Pramaan is an educational demonstration. Session identifiers are not an authentication control; anyone with access to a browser session may interact with its virtual state.</div>
      </article>
    </div>
  </div>
);
