import React from 'react';
import { Link } from 'react-router-dom';

export const PrivacyPolicy: React.FC = () => {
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
          <h1 className="font-editorial text-4xl text-[#141413]">Privacy Policy</h1>
          <p className="mt-2 text-xs text-[#52504B]">
            Effective Date: 10 December 2026 | Pramaan Research Desk (PromptWaves Submission)
          </p>

          <div className="mt-6 space-y-4 text-sm leading-relaxed text-[#141413]">
            <p>
              Pramaan operates strictly as a research and educational paper-portfolio workstation. No personal brokerage accounts, bank credentials, PAN numbers, Aadhaar identifiers, or real-money payment methods are collected or stored.
            </p>
            <h2 className="text-sm font-bold uppercase tracking-wider text-[#52504B]">
              1. Data Processed During Analysis
            </h2>
            <p>
              When you select an NSE ticker or inject a custom Market Shock document for live evaluation, the text is scanned locally by our deterministic sanitizer, stored temporarily in the run audit log (SQLite), and optionally forwarded inside Spotlighting delimiters to the configured LLM provider strictly for structured fact extraction and multi-agent synthesis.
            </p>
            <h2 className="text-sm font-bold uppercase tracking-wider text-[#52504B]">
              2. Browser Audio Playback
            </h2>
            <p>
              Plain-English and Hindi audio summaries use your browser&apos;s built-in Web Speech API (`window.speechSynthesis`). No voice recordings or microphone streams are captured or transmitted.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
