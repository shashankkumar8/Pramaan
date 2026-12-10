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
    <section className="border border-[#E2DDD3] bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2DDD3] pb-3">
        <div>
          <h2 className="font-editorial text-2xl text-[#141413]">
            Multi-Agent Forensic Debate &amp; Likelihood Ratio Desk
          </h2>
          <p className="text-xs text-[#52504B]">
            Analysts submit discrete Likelihood Ratio buckets backed by Verification Compiler quotes. Click any badge to inspect SHA-256 offsets.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 border border-[#14532D]/30 bg-[#ECFDF5] px-3 py-1.5">
          <ShieldCheck className="h-4 w-4 text-[#14532D]" />
          <span className="font-mono-num text-xs font-semibold text-[#14532D]">
            Audit Integrity: {verificationStats.verified_claims}/{verificationStats.total_claims} Verified ({verificationStats.integrity_score_pct}%)
          </span>
          <span className="font-mono-num border-l border-[#14532D]/25 pl-2 text-[11px] font-semibold text-[#14532D]">
            Numeric Tie-Out: {verificationStats.numeric_tieout_pct}%
          </span>
          {verificationStats.stripped_hallucinations > 0 && (
            <span className="font-mono-num border-l border-[#14532D]/25 pl-2 text-[11px] font-semibold text-[#991B1B]">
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
            ? 'bg-[#ECFDF5] text-[#14532D] border-[#14532D]/25'
            : isBear
            ? 'bg-[#FEF2F2] text-[#991B1B] border-[#991B1B]/25'
            : 'bg-[#FFFBEB] text-[#92400E] border-[#92400E]/25';

          return (
            <article
              key={agent.agent_name}
              className="flex flex-col justify-between border border-[#E2DDD3] bg-[#F7F4EE] p-3.5"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="text-sm font-bold text-[#141413]">{agent.agent_name}</h3>
                    <div className="text-[11px] text-[#52504B]">{agent.agent_role}</div>
                  </div>
                  <span className={`font-mono-num border px-1.5 py-0.5 text-[10px] font-semibold uppercase ${stanceStyle}`}>
                    {agent.stance}
                  </span>
                </div>

                <p className="mt-2.5 text-xs leading-relaxed text-[#141413]">{agent.summary}</p>

                <div className="mt-3 space-y-2 border-t border-[#E2DDD3] pt-2.5">
                  {agent.claims.map((claim, idx) => (
                    <div key={idx} className="border border-[#E2DDD3] bg-white p-2.5 text-xs">
                      <p className="text-[#141413]">{claim.claim_text}</p>
                      <div className="mt-2 flex flex-wrap items-center justify-between gap-1.5">
                        <span className="inline-flex items-center gap-1 text-[10px] font-medium text-[#14532D]">
                          <CheckCircle2 className="h-3 w-3" />
                          {claim.lr_strength}
                        </span>
                        <button
                          type="button"
                          onClick={() => onCitationClick(claim.citation)}
                          className="font-mono-num rounded-[2px] border border-[#0F172A]/25 bg-[#F7F4EE] px-1.5 py-0.5 text-[10px] font-semibold text-[#0F172A] hover:bg-[#0F172A] hover:text-white"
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
        <div className="mt-4 border border-[#E2DDD3] bg-[#F7F4EE] p-3.5">
          <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#141413]">
            <Scale className="h-4 w-4 text-[#0F172A]" />
            Chief Judge Synthesis &amp; Contradiction Resolution
          </div>
          <ul className="mt-2 space-y-1 text-xs text-[#52504B]">
            {verdict.resolved_contradictions.map((rc, i) => (
              <li key={i}>- {rc}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
};
