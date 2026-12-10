import React from 'react';
import { CheckCircle2, Scale, ShieldCheck } from 'lucide-react';
import type { AgentArgument, Citation, JudgeVerdict, VerificationStats } from '../types';

interface DebateDeskPanelProps {
  debate: AgentArgument[];
  verdict: JudgeVerdict;
  verificationStats: VerificationStats;
  onCitationClick: (citation: Citation) => void;
}

export const DebateDeskPanel: React.FC<DebateDeskPanelProps> = ({
  debate,
  verdict,
  verificationStats,
  onCitationClick,
}) => {
  return (
    <section className="border border-[#E2E8F0] bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2E8F0] pb-3">
        <div>
          <h2 className="font-editorial text-2xl text-[#10263F]">
            Multi-Agent Forensic Debate &amp; Likelihood Ratio Desk
          </h2>
          <p className="text-xs text-[#64748B]">
            Analysts submit discrete Likelihood Ratio buckets backed by Verification Compiler quotes. Click any badge to inspect SHA-256 offsets.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 border border-[#287A68]/30 bg-[#EFF8F3] px-3 py-1.5">
          <ShieldCheck className="h-4 w-4 text-[#287A68]" />
          <span className="font-mono-num text-xs font-semibold text-[#287A68]">
            Audit Integrity: {verificationStats.verified_claims}/{verificationStats.total_claims} Verified ({verificationStats.integrity_score_pct}%)
          </span>
          <span className="font-mono-num border-l border-[#287A68]/25 pl-2 text-[11px] font-semibold text-[#287A68]">
            Numeric Tie-Out: {verificationStats.numeric_tieout_pct}%
          </span>
          {verificationStats.stripped_hallucinations > 0 && (
            <span className="font-mono-num border-l border-[#287A68]/25 pl-2 text-[11px] font-semibold text-[#991B1B]">
              {verificationStats.stripped_hallucinations} Stripped
            </span>
          )}
        </div>
      </div>

      <div className="mt-4 grid gap-4 md:grid-cols-3">
        {debate.map((agent) => {
          const isBull = agent.agent_name.toLowerCase().includes('bull');
          const isBear = agent.agent_name.toLowerCase().includes('bear');
          const stanceStyle = isBull
            ? 'bg-[#EFF8F3] text-[#287A68] border-[#287A68]/25'
            : isBear
            ? 'bg-[#FEF2F2] text-[#991B1B] border-[#991B1B]/25'
            : 'bg-[#FFFBEB] text-[#8B5B1B] border-[#8B5B1B]/25';

          return (
            <article
              key={agent.agent_name}
              className="flex flex-col justify-between border border-[#E2E8F0] bg-[#F5F7FA] p-3.5"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="text-sm font-bold text-[#10263F]">{agent.agent_name}</h3>
                    <div className="text-[11px] text-[#64748B]">{agent.agent_role}</div>
                  </div>
                  <span className={`font-mono-num border px-1.5 py-0.5 text-[10px] font-semibold uppercase ${stanceStyle}`}>
                    {agent.stance}
                  </span>
                </div>

                <p className="mt-2.5 text-xs leading-relaxed text-[#10263F]">{agent.summary}</p>

                <div className="mt-3 space-y-2 border-t border-[#E2E8F0] pt-2.5">
                  {agent.claims.map((claim, idx) => (
                    <div key={idx} className="border border-[#E2E8F0] bg-white p-2.5 text-xs">
                      <p className="text-[#10263F]">{claim.claim_text}</p>
                      <div className="mt-2 flex flex-wrap items-center justify-between gap-1.5">
                        <span className="inline-flex items-center gap-1 text-[10px] font-medium text-[#287A68]">
                          <CheckCircle2 className="h-3 w-3" />
                          {claim.lr_strength}
                        </span>
                        <button
                          type="button"
                          onClick={() => onCitationClick(claim.citation)}
                          className="font-mono-num rounded-[2px] border border-[#15385A]/25 bg-[#F5F7FA] px-1.5 py-0.5 text-[10px] font-semibold text-[#15385A] hover:bg-[#15385A] hover:text-white"
                        >
                          [{claim.citation.doc_id}:{claim.citation.passage_id}]
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </article>
          );
        })}
      </div>

      {verdict.resolved_contradictions.length > 0 && (
        <div className="mt-4 border border-[#E2E8F0] bg-[#F5F7FA] p-3.5">
          <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#10263F]">
            <Scale className="h-4 w-4 text-[#15385A]" />
            Chief Judge Synthesis &amp; Contradiction Resolution
          </div>
          <ul className="mt-2 space-y-1 text-xs text-[#64748B]">
            {verdict.resolved_contradictions.map((rc, i) => (
              <li key={i}>- {rc}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
};
