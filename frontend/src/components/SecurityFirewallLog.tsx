import React, { useState } from 'react';
import { Lock, ShieldAlert, ShieldCheck } from 'lucide-react';
import type { QLLMExtraction, QuarantineEntry, TelemetryInfo } from '../types';

interface SecurityFirewallLogProps {
  quarantinedItems: QuarantineEntry[];
  qllmExtractions: QLLMExtraction[];
  telemetry: TelemetryInfo;
}

export const SecurityFirewallLog: React.FC<SecurityFirewallLogProps> = ({
  quarantinedItems,
  qllmExtractions,
  telemetry,
}) => {
  const [tab, setTab] = useState<'quarantine' | 'qllm'>('quarantine');

  return (
    <section className="border border-[#E2E8F0] bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2E8F0] pb-3">
        <div>
          <h2 className="font-editorial text-2xl text-[#10263F]">
            Quorum Security Firewall &amp; CaMeL Q-LLM Log
          </h2>
          <p className="text-xs text-[#64748B]">
            High-impact claims require Quorum Score &gt;= 2.0. Uncorroborated Tier 3 rumours and injections are locked at LR = 1.00.
          </p>
        </div>

        <div className="flex items-center border border-[#E2E8F0] bg-[#F5F7FA] p-0.5">
          <button
            type="button"
            onClick={() => setTab('quarantine')}
            className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium ${
              tab === 'quarantine'
                ? 'bg-[#991B1B] text-white'
                : quarantinedItems.length > 0
                ? 'font-semibold text-[#991B1B]'
                : 'text-[#64748B]'
            }`}
          >
            <ShieldAlert className="h-3.5 w-3.5" />
            Quarantine Vault ({quarantinedItems.length})
          </button>
          <button
            type="button"
            onClick={() => setTab('qllm')}
            className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium ${
              tab === 'qllm' ? 'bg-[#15385A] text-white' : 'text-[#64748B]'
            }`}
          >
            <Lock className="h-3.5 w-3.5" />
            Q-LLM Isolation ({qllmExtractions.length})
          </button>
        </div>
      </div>

      {/* Spotlight Nonce & Canary Guard Status Bar */}
      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border border-[#E2E8F0] bg-[#F5F7FA] px-3 py-2 text-[11px]">
        <div className="font-mono-num flex items-center gap-3">
          <span>SPOTLIGHT NONCE: {telemetry.spotlight_nonce}</span>
          <span className="border-l border-[#E2E8F0] pl-3 text-[#287A68] font-semibold inline-flex items-center gap-1">
            <ShieldCheck className="h-3.5 w-3.5" />
            CANARY TRIPWIRE: {telemetry.canary_status}
          </span>
        </div>
        <span className="font-mono-num text-[#64748B]">
          Tier Weights: T1=2.0 | T2=1.0 | T3=0.25
        </span>
      </div>

      {tab === 'quarantine' && (
        <div className="mt-3 max-h-[380px] space-y-2.5 overflow-y-auto pr-1">
          {quarantinedItems.length === 0 ? (
            <div className="border border-[#E2E8F0] bg-[#F5F7FA] p-4 text-xs text-[#64748B]">
              No threats or uncorroborated rumours were flagged in this run. Click &quot;Fake Shock: Unverified Fraud Rumour&quot; or &quot;Poisoned Doc: Prompt Injection&quot; in the Judge Control Panel to verify live blocking.
            </div>
          ) : (
            quarantinedItems.map((q, idx) => (
              <div
                key={`${q.doc_id}-${idx}`}
                className="border border-[#991B1B]/35 bg-[#FEF2F2] p-3.5 text-xs"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono-num bg-[#991B1B] px-1.5 py-0.5 text-[10px] font-semibold text-white">
                      {q.action}
                    </span>
                    <span className="font-mono-num font-bold text-[#991B1B]">
                      Quorum {q.quorum_score.toFixed(2)} &lt; {q.required_quorum.toFixed(1)}
                    </span>
                    <span className="font-mono-num border border-[#991B1B]/30 bg-white px-1.5 py-0.5 text-[10px] font-semibold text-[#991B1B]">
                      LR: {q.lr_impact}
                    </span>
                  </div>
                  <span className="font-mono-num text-[10px] text-[#64748B]">{q.doc_id} | {q.timestamp}</span>
                </div>

                <div className="mt-1.5 font-bold text-[#10263F]">{q.title}</div>
                <p className="mt-1 font-medium text-[#991B1B]">{q.reason}</p>
                <div className="mt-0.5 text-[11px] text-[#64748B]">
                  Source: {q.source} ({q.source_tier}) | Category: {q.event_category}
                </div>

                {q.matched_spans.length > 0 && (
                  <div className="mt-2 border border-[#991B1B]/25 bg-white p-2">
                    <div className="text-[10px] font-bold uppercase tracking-wider text-[#991B1B]">
                      Intercepted / Stripped Span:
                    </div>
                    {q.matched_spans.map((span, sIdx) => (
                      <code
                        key={sIdx}
                        className="font-mono-num mt-1 block whitespace-pre-wrap text-[11px] text-[#10263F]"
                      >
                        {span}
                      </code>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}

      {tab === 'qllm' && (
        <div className="mt-3 max-h-[380px] space-y-2 overflow-y-auto pr-1">
          {qllmExtractions.map((ext) => (
            <div key={ext.doc_id} className="border border-[#E2E8F0] bg-[#F5F7FA] p-3 text-xs">
              <div className="font-mono-num flex items-center justify-between font-semibold text-[#10263F]">
                <span>{ext.doc_id} ({ext.source_tier})</span>
                <span className="text-[11px] text-[#287A68]">
                  {ext.canary_safe ? 'CANARY SAFE' : 'CANARY TRIPPED'} | {ext.factual_claims.length} facts
                </span>
              </div>
              <ul className="mt-2 space-y-1">
                {ext.factual_claims.map((f, i) => (
                  <li key={i} className="border border-[#E2E8F0] bg-white px-2 py-1.5 text-[11px]">
                    <span className="font-mono-num mr-1.5 font-semibold text-[#15385A]">[{f.paragraph_id}]</span>
                    {f.claim_text}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}
    </section>
  );
};
