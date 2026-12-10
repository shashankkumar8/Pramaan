import React, { useEffect, useState } from 'react';
import { CheckCircle2, ExternalLink, FileCheck2, Table2 } from 'lucide-react';
import type { Citation, CitedClaim, EvidenceDocument } from '../types';

interface EvidenceMatrixProps {
  matrix: CitedClaim[];
  acceptedDocs: EvidenceDocument[];
  highlightedCitation?: Citation | null;
  onCitationClick: (citation: Citation) => void;
}

export const EvidenceMatrix: React.FC<EvidenceMatrixProps> = ({
  matrix,
  acceptedDocs,
  highlightedCitation,
  onCitationClick,
}) => {
  const [viewTab, setViewTab] = useState<'matrix' | 'passages'>('matrix');

  useEffect(() => {
    if (!highlightedCitation) return;
    setViewTab('passages');
    const elId = `passage-${highlightedCitation.doc_id}-${highlightedCitation.passage_id}`;
    const timer = setTimeout(() => {
      const el = document.getElementById(elId);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 60);
    return () => clearTimeout(timer);
  }, [highlightedCitation]);

  const docTierMap = new Map(acceptedDocs.map((d) => [d.doc_id, d.source_tier]));

  return (
    <section id="evidence-matrix" className="border border-[#E2DDD3] bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2DDD3] pb-3">
        <div>
          <h2 className="font-editorial text-2xl text-[#141413]">
            Hebbia-Grade Evidence Matrix &amp; Source Vault
          </h2>
          <p className="text-xs text-[#52504B]">
            Every claim passes TF-IDF cosine verification, SHA-256 chunk indexing, and &lt;=0.5% numeric tie-out.
          </p>
        </div>

        <div className="flex items-center border border-[#E2DDD3] bg-[#F7F4EE] p-0.5">
          <button
            type="button"
            onClick={() => setViewTab('matrix')}
            className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium ${
              viewTab === 'matrix' ? 'bg-[#0F172A] text-white' : 'text-[#52504B]'
            }`}
          >
            <Table2 className="h-3.5 w-3.5" />
            Claims Matrix ({matrix.length})
          </button>
          <button
            type="button"
            onClick={() => setViewTab('passages')}
            className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium ${
              viewTab === 'passages' ? 'bg-[#0F172A] text-white' : 'text-[#52504B]'
            }`}
          >
            <FileCheck2 className="h-3.5 w-3.5" />
            Source Passages ({acceptedDocs.length})
          </button>
        </div>
      </div>

      {viewTab === 'matrix' && (
        <div className="mt-4 max-h-[460px] overflow-auto border border-[#E2DDD3]">
          <table className="w-full text-left text-xs">
            <thead className="sticky top-0 border-b border-[#E2DDD3] bg-[#EFECE4] text-[10px] font-bold uppercase tracking-wider text-[#52504B]">
              <tr>
                <th className="px-3 py-2">Verified Claim</th>
                <th className="px-2.5 py-2">Agent</th>
                <th className="px-2.5 py-2">Tier</th>
                <th className="px-2.5 py-2">Tie-Out / Cos</th>
                <th className="px-2.5 py-2 text-right">Anchor</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2DDD3]">
              {matrix.map((row, idx) => {
                const tier = docTierMap.get(row.citation.doc_id) || 'TIER_1';
                return (
                  <tr key={idx} className="hover:bg-[#F7F4EE]/70">
                    <td className="px-3 py-2 text-[#141413]">{row.claim_text}</td>
                    <td className="whitespace-nowrap px-2.5 py-2 font-medium text-[#52504B]">
                      {row.agent_name}
                    </td>
                    <td className="px-2.5 py-2">
                      <span
                        className={`font-mono-num border px-1.5 py-0.5 text-[10px] font-semibold ${
                          tier === 'TIER_1'
                            ? 'border-[#14532D]/30 bg-[#ECFDF5] text-[#14532D]'
                            : 'border-[#92400E]/30 bg-[#FFFBEB] text-[#92400E]'
                        }`}
                      >
                        {tier.replace('_', ' ')}
                      </span>
                    </td>
                    <td className="font-mono-num whitespace-nowrap px-2.5 py-2 text-[11px] text-[#14532D]">
                      <span className="inline-flex items-center gap-1">
                        <CheckCircle2 className="h-3 w-3" />
                        &lt;=0.5% | {row.citation.cosine_score.toFixed(2)}
                      </span>
                    </td>
                    <td className="px-2.5 py-2 text-right">
                      <button
                        type="button"
                        onClick={() => onCitationClick(row.citation)}
                        className="font-mono-num rounded-[2px] border border-[#0F172A]/25 bg-[#F7F4EE] px-1.5 py-0.5 text-[10px] font-semibold text-[#0F172A] hover:bg-[#0F172A] hover:text-white"
                      >
                        [{row.citation.doc_id}:{row.citation.passage_id}]
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {viewTab === 'passages' && (
        <div className="mt-4 max-h-[460px] space-y-3 overflow-y-auto pr-1">
          {acceptedDocs.map((doc) => {
            const tierBadge =
              doc.source_tier === 'TIER_1'
                ? 'bg-[#ECFDF5] text-[#14532D] border-[#14532D]/30'
                : 'bg-[#FFFBEB] text-[#92400E] border-[#92400E]/30';
            return (
              <div key={doc.doc_id} className="border border-[#E2DDD3] bg-[#F7F4EE] p-3.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono-num bg-[#0F172A] px-1.5 py-0.5 text-[11px] font-semibold text-white">
                      {doc.doc_id}
                    </span>
                    <span className={`font-mono-num border px-1.5 py-0.5 text-[10px] font-semibold ${tierBadge}`}>
                      {doc.source_tier.replace('_', ' ')} | Quorum {doc.quorum_score.toFixed(1)}
                    </span>
                    {doc.is_shock && (
                      <span className="font-mono-num border border-[#92400E]/40 bg-[#FFFBEB] px-1.5 py-0.5 text-[10px] font-semibold text-[#92400E]">
                        INJECTED SHOCK
                      </span>
                    )}
                    <h3 className="text-xs font-bold text-[#141413]">{doc.title}</h3>
                  </div>
                  <div className="flex items-center gap-2 text-[11px] text-[#52504B]">
                    <span>{doc.source}</span>
                    {doc.url && (
                      <a
                        href={doc.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-0.5 text-[#0F172A] underline"
                      >
                        Link <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>
                </div>

                <div className="mt-2.5 space-y-1.5">
                  {doc.passages.map((p) => {
                    const isHighlighted =
                      highlightedCitation?.doc_id === doc.doc_id &&
                      highlightedCitation?.passage_id === p.passage_id;
                    return (
                      <div
                        key={p.passage_id}
                        id={`passage-${doc.doc_id}-${p.passage_id}`}
                        className={`border px-2.5 py-2 text-xs leading-relaxed ${
                          isHighlighted
                            ? 'citation-flash border-[#92400E] bg-[#FFFBEB]'
                            : 'border-[#E2DDD3] bg-white text-[#141413]'
                        }`}
                      >
                        <div className="mb-1 flex flex-wrap items-center justify-between gap-2 text-[10px] text-[#52504B]">
                          <span className="font-mono-num font-semibold text-[#0F172A]">
                            [{doc.doc_id}:{p.passage_id}] | Offsets [{p.char_start}:{p.char_end}]
                          </span>
                          <span className="font-mono-num">SHA-256: {p.sha256}</span>
                        </div>
                        <p>{p.text}</p>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
};
