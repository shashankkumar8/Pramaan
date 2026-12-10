import React, { useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Play,
  Plus,
  RotateCcw,
  ShieldAlert,
  Trash2,
  Zap,
} from 'lucide-react';
import type { MarketShockInput, PipelineStepTiming, ShockPreset } from '../types';

interface ShockControlPanelProps {
  presets: ShockPreset[];
  queuedShocks: MarketShockInput[];
  onAddShock: (shock: MarketShockInput, autoRun?: boolean) => void;
  onRemoveShock: (index: number) => void;
  onClearShocks: () => void;
  onReRunDesk: () => void;
  loading: boolean;
  timings: PipelineStepTiming[];
}

const DEFAULT_SOURCE_LABEL = 'User-supplied text (unverified)';

export const ShockControlPanel: React.FC<ShockControlPanelProps> = ({
  presets,
  queuedShocks,
  onAddShock,
  onRemoveShock,
  onClearShocks,
  onReRunDesk,
  loading,
  timings,
}) => {
  const [showCustomForm, setShowCustomForm] = useState(false);
  const [title, setTitle] = useState('');
  const [source, setSource] = useState(DEFAULT_SOURCE_LABEL);
  const [content, setContent] = useState('');

  const handleCustomAdd = (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !content.trim()) return;
    onAddShock(
      {
        title: title.trim(),
        source: source.trim() || DEFAULT_SOURCE_LABEL,
        content: content.trim(),
        shock_kind: 'custom',
      },
      true
    );
    setTitle('');
    setContent('');
    setShowCustomForm(false);
  };

  return (
    <section className="border border-[#E2E8F0] bg-white p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <Zap className="h-4 w-4 text-[#8B5B1B]" />
            <h2 className="text-xs font-bold uppercase tracking-[0.12em] text-[#10263F]">
              Event Scenario Lab
            </h2>
          </div>
          <p className="mt-0.5 text-xs text-[#64748B]">
            Test a sourced macro scenario, an unverified allegation, or a hostile text payload and inspect the resulting evidence and model changes.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setShowCustomForm((s) => !s)}
            className="flex items-center gap-1 rounded-[2px] border border-[#E2E8F0] bg-[#F5F7FA] px-2.5 py-1.5 text-xs font-medium text-[#10263F] hover:border-[#15385A]"
          >
            <Plus className="h-3.5 w-3.5" />
            Custom Event
            {showCustomForm ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
          </button>

          {queuedShocks.length > 0 && (
            <button
              type="button"
              disabled={loading}
              onClick={onClearShocks}
              className="flex items-center gap-1 rounded-[2px] border border-[#E2E8F0] bg-white px-2.5 py-1.5 text-xs font-medium text-[#64748B] hover:border-[#991B1B] hover:text-[#991B1B]"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Reset Baseline
            </button>
          )}

          <button
            type="button"
            disabled={loading}
            onClick={onReRunDesk}
            className="flex items-center gap-1.5 rounded-[2px] bg-[#15385A] px-3.5 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#0E2B48] disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5" />
            {loading ? 'Executing Pipeline...' : 'Re-Run Desk'}
          </button>
        </div>
      </div>

      {/* 3 Instant Shock Preset Buttons */}
      <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-[#E2E8F0] pt-3">
        <span className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
          Scenario presets:
        </span>
        {presets.map((p) => {
          const isReal = p.kind === 'real';
          const isFake = p.kind === 'fake';
          return (
            <button
              key={p.id}
              type="button"
              disabled={loading}
              onClick={() => onAddShock(p.shock, true)}
              className={`flex items-center gap-1.5 rounded-[2px] border px-2.5 py-1 text-xs font-medium transition-colors disabled:opacity-50 ${
                isReal
                  ? 'border-[#B7791F]/40 bg-[#FFFBEB] text-[#8B5B1B] hover:border-[#8B5B1B]'
                  : isFake
                  ? 'border-[#991B1B]/30 bg-[#FEF2F2] text-[#991B1B] hover:border-[#991B1B]'
                  : 'border-[#15385A]/30 bg-[#F1F5F9] text-[#10263F] hover:border-[#15385A]'
              }`}
            >
              {isReal ? (
                <AlertTriangle className="h-3.5 w-3.5" />
              ) : (
                <ShieldAlert className="h-3.5 w-3.5" />
              )}
              {p.label}
            </button>
          );
        })}
      </div>

      {/* Custom Free-Text + Source-Tier Selector */}
      {showCustomForm && (
        <form
          onSubmit={handleCustomAdd}
          className="mt-3 grid gap-3 border border-[#E2E8F0] bg-[#F5F7FA] p-3 sm:grid-cols-2"
        >
          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
              Event / Filing Title
            </label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g., RBI Announces +50 bps Repo Rate Hike"
              className="mt-1 w-full rounded-[2px] border border-[#E2E8F0] bg-white px-2.5 py-1.5 text-xs text-[#10263F] focus:border-[#15385A] focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
              Source label (display only)
            </label>
            <input
              type="text"
              value={source}
              onChange={(e) => setSource(e.target.value)}
              placeholder="Publisher or source name"
              className="mt-1 w-full rounded-[2px] border border-[#E2E8F0] bg-white px-2.5 py-1.5 text-xs text-[#10263F] focus:border-[#15385A] focus:outline-none"
            />
            <p className="mt-1 text-[10px] leading-4 text-[#64748B]">A typed label does not authenticate a source. Custom text is always treated as unverified and cannot grant itself Tier 1 status.</p>
          </div>
          <div className="sm:col-span-2">
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
              Raw Text / Filing Excerpt / Prompt-Injection Payload
            </label>
            <textarea
              required
              rows={3}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Paste live event text, fraud rumour, or injection payload..."
              className="mt-1 w-full rounded-[2px] border border-[#E2E8F0] bg-white px-2.5 py-1.5 text-xs text-[#10263F] focus:border-[#15385A] focus:outline-none"
            />
          </div>
          <div className="flex justify-end gap-2 sm:col-span-2">
            <button
              type="button"
              onClick={() => setShowCustomForm(false)}
              className="rounded-[2px] border border-[#E2E8F0] bg-white px-3 py-1.5 text-xs font-medium text-[#64748B]"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="rounded-[2px] bg-[#15385A] px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-[#0E2B48]"
            >
              Inject &amp; Re-Run Desk
            </button>
          </div>
        </form>
      )}

      {/* Queued Shocks */}
      {queuedShocks.length > 0 && (
        <div className="mt-3 space-y-1.5 border-t border-[#E2E8F0] pt-2.5">
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
            Active Injected Shocks ({queuedShocks.length}):
          </div>
          {queuedShocks.map((s, idx) => (
            <div
              key={`${s.title}-${idx}`}
              className="flex items-center justify-between gap-2 border border-[#E2E8F0] bg-[#F5F7FA] px-2.5 py-1.5 text-xs"
            >
              <div className="min-w-0">
                <span className="font-mono-num mr-2 font-semibold text-[#15385A]">
                  SHK-0{idx + 1}
                </span>
                <span className="font-medium text-[#10263F]">{s.title}</span>
                <span className="ml-2 text-[#64748B]">({s.source})</span>
              </div>
              <button
                type="button"
                onClick={() => onRemoveShock(idx)}
                className="shrink-0 text-[#64748B] hover:text-[#991B1B]"
                title="Remove shock"
              >
                <Trash2 className="h-3.5 w-3.5" />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* 4-Stage Pipeline Execution Timeline */}
      {timings.length > 0 && (
        <div className="mt-3 grid grid-cols-2 gap-2 border-t border-[#E2E8F0] pt-2.5 lg:grid-cols-4">
          {timings.map((t, i) => (
            <div
              key={t.step}
              className="flex items-start gap-2 border border-[#E2E8F0] bg-[#F1F5F9]/60 px-2.5 py-1.5"
            >
              <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#287A68]" />
              <div className="min-w-0">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] font-semibold text-[#10263F]">
                    {i + 1}. {t.step}
                  </span>
                  <span className="font-mono-num text-[10px] font-medium text-[#64748B]">
                    {t.duration_ms}ms
                  </span>
                </div>
                <p className="truncate text-[11px] text-[#64748B]" title={t.detail}>
                  {t.detail}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
};
