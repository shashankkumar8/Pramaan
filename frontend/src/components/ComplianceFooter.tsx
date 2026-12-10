import React from 'react';
import { Link } from 'react-router-dom';
import { getSourceDownloadUrl } from '../api';
import type { TelemetryInfo } from '../types';

interface ComplianceFooterProps {
  telemetry?: TelemetryInfo | null;
  runId?: string;
}

export const ComplianceFooter: React.FC<ComplianceFooterProps> = ({ telemetry, runId }) => {
  return (
    <footer className="mt-8 border-t border-[#E2DDD3] bg-white">
      <div className="mx-auto max-w-[1480px] px-4 py-4 sm:px-6">
        {telemetry && (
          <div className="mb-3 flex flex-wrap items-center justify-between gap-3 border border-[#E2DDD3] bg-[#F7F4EE] px-3 py-2 text-[11px]">
            <div className="font-mono-num flex flex-wrap items-center gap-x-4 gap-y-1 text-[#141413]">
              <span>RUN: {runId}</span>
              <span>PROVIDER: {telemetry.provider}</span>
              <span>Q-LLM: {telemetry.fast_model}</span>
              <span>DEBATE: {telemetry.reasoning_model}</span>
              <span>NONCE: {telemetry.spotlight_nonce}</span>
            </div>
            <div className="font-mono-num flex flex-wrap items-center gap-x-4 gap-y-1 font-semibold text-[#141413]">
              <span>TOKENS: {telemetry.total_tokens.toLocaleString('en-IN')}</span>
              <span>COST: ₹{telemetry.estimated_cost_inr.toFixed(4)}/run</span>
              <span>LATENCY: {telemetry.total_latency_ms}ms</span>
            </div>
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-4 text-xs text-[#52504B]">
          <p>
            Research &amp; Educational Paper Portfolio Only. Not SEBI-registered investment advice. No real money is traded. Market investments carry risk of capital loss.
          </p>
          <div className="flex items-center gap-4 font-medium text-[#141413]">
            <Link to="/" className="hover:underline">
              Overview
            </Link>
            <Link to="/desk" className="hover:underline">
              Research Desk
            </Link>
            <Link to="/privacy" className="hover:underline">
              Privacy Policy
            </Link>
            <Link to="/terms" className="hover:underline">
              Terms &amp; Disclosures
            </Link>
            <a
              href={getSourceDownloadUrl()}
              download="pramaan-v2.zip"
              className="font-mono-num border border-[#E2DDD3] bg-[#F7F4EE] px-2 py-0.5 text-[11px] font-semibold text-[#0F172A] hover:border-[#0F172A]"
            >
              Download Source (.zip)
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
};
