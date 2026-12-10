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
    <section id="evidence-matrix" className="border border-[#E2E8F0] bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2E8F0] pb-3">
        <div>
          <h2 className="font-editorial text-2xl text-[#10263F]">
            Evidence Matrix &amp; Source Vault
          </h2>
          <p className="text-xs text-[#64748B]">
            Displayed claims passed the configured passage-similarity and cited-passage numeric checks.
          </p>
        </div>

        <div className="flex items-center border border-[#E2E8F0] bg-[#F5F7FA] p-0.5">
          <button
            type="button"
            onClick={() => setViewTab('matrix')}
            className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium ${
              viewTab === 'matrix' ? 'bg-[#15385A] text-white' : 'text-[#64748B]'
            }`}
          >
            <Table2 className="h-3.5 w-3.5" />
            Claims Matrix ({matrix.length})
          </button>
          <button
            type="button"
            onClick={() => setViewTab('passages')}
            className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium ${
              viewTab === 'passages' ? 'bg-[#15385A] text-white' : 'text-[#64748B]'
            }`}
          >
            <FileCheck2 className="h-3.5 w-3.5" />
            Source Passages ({acceptedDocs.length})
          </button>
        </div>
      </div>

      {viewTab === 'matrix' && (
        <div className="mt-4 max-h-[460px] overflow-auto border border-[#E2E8F0]">
          <table className="w-full text-left text-xs">
            <thead className="sticky top-0 border-b border-[#E2E8F0] bg-[#F1F5F9] text-[10px] font-bold uppercase tracking-wider text-[#64748B]">
              <tr>
                <th className="px-3 py-2">Verified Claim</th>
                <th className="px-2.5 py-2">Agent</th>
                <th className="px-2.5 py-2">Tier</th>
                <th className="px-2.5 py-2">Tie-Out / Cos</th>
                <th className="px-2.5 py-2 text-right">Anchor</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0]">
              {matrix.map((row, idx) => {
                const tier = docTierMap.get(row.citation.doc_id) || 'TIER_1';
                return (
                  <tr key={idx} className="hover:bg-[#F5F7FA]/70">
                    <td className="px-3 py-2 text-[#10263F]">{row.claim_text}</td>
                    <td className="whitespace-nowrap px-2.5 py-2 font-medium text-[#64748B]">
                      {row.agent_name}
                    </td>
                    <td className="px-2.5 py-2">
                      <span
                        className={`font-mono-num border px-1.5 py-0.5 text-[10px] font-semibold ${
                          tier === 'TIER_1'
                            ? 'border-[#287A68]/30 bg-[#EFF8F3] text-[#287A68]'
                            : 'border-[#8B5B1B]/30 bg-[#FFFBEB] text-[#8B5B1B]'
                        }`}
                      >
                        {tier.replace('_', ' ')}
                      </span>
                    </td>
                    <td className="font-mono-num whitespace-nowrap px-2.5 py-2 text-[11px] text-[#287A68]">
                      <span className="inline-flex items-center gap-1">
                        <CheckCircle2 className="h-3 w-3" />
                        &lt;=0.5% | {row.citation.cosine_score.toFixed(2)}
                      </span>
                    </td>
                    <td className="px-2.5 py-2 text-right">
                      <button
                        type="button"
                        onClick={() => onCitationClick(row.citation)}
                        className="font-mono-num rounded-[2px] border border-[#15385A]/25 bg-[#F5F7FA] px-1.5 py-0.5 text-[10px] font-semibold text-[#15385A] hover:bg-[#15385A] hover:text-white"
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
                ? 'bg-[#EFF8F3] text-[#287A68] border-[#287A68]/30'
                : 'bg-[#FFFBEB] text-[#8B5B1B] border-[#8B5B1B]/30';
            return (
              <div key={doc.doc_id} className="border border-[#E2E8F0] bg-[#F5F7FA] p-3.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono-num bg-[#15385A] px-1.5 py-0.5 text-[11px] font-semibold text-white">
                      {doc.doc_id}
                    </span>
                    <span className={`font-mono-num border px-1.5 py-0.5 text-[10px] font-semibold ${tierBadge}`}>
                      {doc.source_tier.replace('_', ' ')} | Quorum {doc.quorum_score.toFixed(1)}
                    </span>
                    {doc.is_shock && (
                      <span className="font-mono-num border border-[#8B5B1B]/40 bg-[#FFFBEB] px-1.5 py-0.5 text-[10px] font-semibold text-[#8B5B1B]">
                        INJECTED SHOCK
                      </span>
                    )}
                    <h3 className="text-xs font-bold text-[#10263F]">{doc.title}</h3>
                  </div>
                  <div className="flex items-center gap-2 text-[11px] text-[#64748B]">
                    <span>{doc.source}</span>
                    {doc.url && (
                      <a
                        href={doc.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-0.5 text-[#15385A] underline"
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
                            ? 'citation-flash border-[#8B5B1B] bg-[#FFFBEB]'
                            : 'border-[#E2E8F0] bg-white text-[#10263F]'
                        }`}
                      >
                        <div className="mb-1 flex flex-wrap items-center justify-between gap-2 text-[10px] text-[#64748B]">
                          <span className="font-mono-num font-semibold text-[#15385A]">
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
