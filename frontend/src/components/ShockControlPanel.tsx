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

const SOURCE_TIER_OPTIONS = [
  { label: 'Tier 1: Reserve Bank of India (RBI Official Press Release)', value: 'Reserve Bank of India (RBI Official Press Release)' },
  { label: 'Tier 1: NSE Corporate Announcement', value: 'NSE Corporate Announcement' },
  { label: 'Tier 2: Economic Times / Reuters Financial Press', value: 'Economic Times / Reuters' },
  { label: 'Tier 3: Telegram Forward / Unverified Social', value: 'Telegram Forward - Unverified Social' },
];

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
  const [source, setSource] = useState(SOURCE_TIER_OPTIONS[0].value);
  const [content, setContent] = useState('');

  const handleCustomAdd = (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !content.trim()) return;
    onAddShock(
      {
        title: title.trim(),
        source: source.trim() || 'Unverified Social Feed',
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
    <section className="border border-[#E2DDD3] bg-white p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <Zap className="h-4 w-4 text-[#92400E]" />
            <h2 className="text-xs font-bold uppercase tracking-[0.12em] text-[#141413]">
              Live Market Shock Control Panel (Judge Feed Injector)
            </h2>
          </div>
          <p className="mt-0.5 text-xs text-[#52504B]">
            Inject a real macro shock, unverified fraud rumour, or poisoned prompt-injection filing and observe live Bayesian &amp; Quorum updates.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setShowCustomForm((s) => !s)}
            className="flex items-center gap-1 rounded-[2px] border border-[#E2DDD3] bg-[#F7F4EE] px-2.5 py-1.5 text-xs font-medium text-[#141413] hover:border-[#0F172A]"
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
              className="flex items-center gap-1 rounded-[2px] border border-[#E2DDD3] bg-white px-2.5 py-1.5 text-xs font-medium text-[#52504B] hover:border-[#991B1B] hover:text-[#991B1B]"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Reset Baseline
            </button>
          )}

          <button
            type="button"
            disabled={loading}
            onClick={onReRunDesk}
            className="flex items-center gap-1.5 rounded-[2px] bg-[#0F172A] px-3.5 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#1E293B] disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5" />
            {loading ? 'Executing Pipeline...' : 'Re-Run Desk'}
          </button>
        </div>
      </div>

      {/* 3 Instant Shock Preset Buttons */}
      <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-[#E2DDD3] pt-3">
        <span className="text-[11px] font-semibold uppercase tracking-wider text-[#52504B]">
          Judge Presets:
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
                  ? 'border-[#D97706]/40 bg-[#FFFBEB] text-[#92400E] hover:border-[#92400E]'
                  : isFake
                  ? 'border-[#991B1B]/30 bg-[#FEF2F2] text-[#991B1B] hover:border-[#991B1B]'
                  : 'border-[#0F172A]/30 bg-[#EFECE4] text-[#141413] hover:border-[#0F172A]'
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
          className="mt-3 grid gap-3 border border-[#E2DDD3] bg-[#F7F4EE] p-3 sm:grid-cols-2"
        >
          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-[#52504B]">
              Event / Filing Title
            </label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g., RBI Announces +50 bps Repo Rate Hike"
              className="mt-1 w-full rounded-[2px] border border-[#E2DDD3] bg-white px-2.5 py-1.5 text-xs text-[#141413] focus:border-[#0F172A] focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-[#52504B]">
              Source Tier Attribution
            </label>
            <select
              value={source}
              onChange={(e) => setSource(e.target.value)}
              className="mt-1 w-full rounded-[2px] border border-[#E2DDD3] bg-white px-2.5 py-1.5 text-xs text-[#141413] focus:border-[#0F172A] focus:outline-none"
            >
              {SOURCE_TIER_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>
          <div className="sm:col-span-2">
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-[#52504B]">
              Raw Text / Filing Excerpt / Prompt-Injection Payload
            </label>
            <textarea
              required
              rows={3}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Paste live event text, fraud rumour, or injection payload..."
              className="mt-1 w-full rounded-[2px] border border-[#E2DDD3] bg-white px-2.5 py-1.5 text-xs text-[#141413] focus:border-[#0F172A] focus:outline-none"
            />
          </div>
          <div className="flex justify-end gap-2 sm:col-span-2">
            <button
              type="button"
              onClick={() => setShowCustomForm(false)}
              className="rounded-[2px] border border-[#E2DDD3] bg-white px-3 py-1.5 text-xs font-medium text-[#52504B]"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="rounded-[2px] bg-[#0F172A] px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-[#1E293B]"
            >
              Inject &amp; Re-Run Desk
            </button>
          </div>
        </form>
      )}

      {/* Queued Shocks */}
      {queuedShocks.length > 0 && (
        <div className="mt-3 space-y-1.5 border-t border-[#E2DDD3] pt-2.5">
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#52504B]">
            Active Injected Shocks ({queuedShocks.length}):
          </div>
          {queuedShocks.map((s, idx) => (
            <div
              key={`${s.title}-${idx}`}
              className="flex items-center justify-between gap-2 border border-[#E2DDD3] bg-[#F7F4EE] px-2.5 py-1.5 text-xs"
            >
              <div className="min-w-0">
                <span className="font-mono-num mr-2 font-semibold text-[#0F172A]">
                  SHK-0{idx + 1}
                </span>
                <span className="font-medium text-[#141413]">{s.title}</span>
                <span className="ml-2 text-[#52504B]">({s.source})</span>
              </div>
              <button
                type="button"
                onClick={() => onRemoveShock(idx)}
                className="shrink-0 text-[#52504B] hover:text-[#991B1B]"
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
        <div className="mt-3 grid grid-cols-2 gap-2 border-t border-[#E2DDD3] pt-2.5 lg:grid-cols-4">
          {timings.map((t, i) => (
            <div
              key={t.step}
              className="flex items-start gap-2 border border-[#E2DDD3] bg-[#EFECE4]/60 px-2.5 py-1.5"
            >
              <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#14532D]" />
              <div className="min-w-0">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] font-semibold text-[#141413]">
                    {i + 1}. {t.step}
                  </span>
                  <span className="font-mono-num text-[10px] font-medium text-[#52504B]">
                    {t.duration_ms}ms
                  </span>
                </div>
                <p className="truncate text-[11px] text-[#52504B]" title={t.detail}>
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
