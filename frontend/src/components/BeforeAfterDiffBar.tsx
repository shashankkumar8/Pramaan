import React from 'react';
import { GitCompare, ShieldAlert } from 'lucide-react';
import type { RunDelta } from '../types';

interface BeforeAfterDiffBarProps {
  runDelta?: RunDelta | null;
}

export const BeforeAfterDiffBar: React.FC<BeforeAfterDiffBarProps> = ({ runDelta }) => {
  if (!runDelta) return null;

  const isZeroShift = runDelta.delta_pct === 0;
  const containerClass = isZeroShift
    ? 'border-[#287A68]/35 bg-[#EFF8F3]'
    : 'border-[#8B5B1B]/40 bg-[#FFFBEB]';
  const accentText = isZeroShift ? 'text-[#287A68]' : 'text-[#8B5B1B]';

  return (
    <section className={`border px-4 py-3 ${containerClass}`}>
      <div className="flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-start gap-2.5">
          {isZeroShift ? (
            <ShieldAlert className={`mt-0.5 h-4 w-4 shrink-0 ${accentText}`} />
          ) : (
            <GitCompare className={`mt-0.5 h-4 w-4 shrink-0 ${accentText}`} />
          )}
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className={`font-bold uppercase tracking-wider ${accentText}`}>
                Before vs After Live Shock Diff:
              </span>
              <span className="font-mono-num font-bold text-[#10263F]">
                Posterior {runDelta.previous_probability_pct}% {'->'} {runDelta.current_probability_pct}% (
                {runDelta.delta_pct >= 0 ? '+' : ''}
                {runDelta.delta_pct}%)
              </span>
              {runDelta.previous_var_95_pct !== null &&
                runDelta.previous_var_95_pct !== undefined &&
                runDelta.current_var_95_pct !== null &&
                runDelta.current_var_95_pct !== undefined && (
                  <span className="font-mono-num border-l border-[#E2E8F0] pl-2 text-[#64748B]">
                    95% VaR: {runDelta.previous_var_95_pct.toFixed(2)}% {'->'} {runDelta.current_var_95_pct.toFixed(2)}%
                  </span>
                )}
            </div>
            <p className="mt-0.5 text-[#64748B]">{runDelta.reason}</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="font-mono-num border border-[#10263F]/20 bg-white px-2 py-0.5 text-[11px] font-semibold text-[#10263F]">
            Quarantined: {runDelta.newly_quarantined_count}
          </span>
          <span
            className={`font-mono-num px-2 py-0.5 text-[11px] font-semibold ${
              isZeroShift ? 'bg-[#287A68] text-white' : 'bg-[#8B5B1B] text-white'
            }`}
          >
            {isZeroShift ? 'ZERO CONTAGION (0% SHIFT)' : 'BAYESIAN SHIFT APPLIED'}
          </span>
        </div>
      </div>
    </section>
  );
};
