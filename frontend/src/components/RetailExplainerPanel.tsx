import React, { useEffect, useState } from 'react';
import { ShieldCheck, Square, Volume2 } from 'lucide-react';
import type { RetailExplanation } from '../types';

interface RetailExplainerPanelProps {
  explanation: RetailExplanation;
  companyName: string;
  expanded?: boolean;
}

type LangTab = 'english' | 'hindi' | 'hinglish';

export const RetailExplainerPanel: React.FC<RetailExplainerPanelProps> = ({
  explanation,
  companyName,
  expanded = false,
}) => {
  const [lang, setLang] = useState<LangTab>('english');
  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    return () => {
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const activeText =
    lang === 'hindi'
      ? explanation.hindi_devanagari
      : lang === 'hinglish'
      ? explanation.hinglish
      : explanation.english_simple;

  const handleToggleSpeech = () => {
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    window.speechSynthesis.cancel();
    const textToSpeak = `${activeText} ${lang === 'english' ? explanation.rupee_10k_example : ''}`;
    const utter = new SpeechSynthesisUtterance(textToSpeak);
    utter.lang = lang === 'hindi' ? 'hi-IN' : 'en-IN';
    utter.rate = 0.96;
    utter.onend = () => setSpeaking(false);
    utter.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utter);
  };

  return (
    <section className="border border-[#E2DDD3] bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2DDD3] pb-3">
        <div>
          <h2 className="font-editorial text-2xl text-[#141413]">
            First-Time Investor Plain-Language Explainer
          </h2>
          <p className="text-xs text-[#52504B]">
            5th-grade educational briefing for {companyName} with deterministic SEBI advisory scrubbing.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center border border-[#E2DDD3] bg-[#F7F4EE] p-0.5">
            {(
              [
                { id: 'english', label: 'English' },
                { id: 'hindi', label: 'हिंदी (Hindi)' },
                { id: 'hinglish', label: 'Hinglish' },
              ] as const
            ).map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => {
                  if (speaking && 'speechSynthesis' in window) {
                    window.speechSynthesis.cancel();
                    setSpeaking(false);
                  }
                  setLang(t.id);
                }}
                className={`px-2.5 py-1 text-xs font-medium ${
                  lang === t.id ? 'bg-[#0F172A] text-white' : 'text-[#52504B]'
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={handleToggleSpeech}
            className="flex items-center gap-1.5 rounded-[2px] bg-[#0F172A] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#1E293B]"
          >
            {speaking ? <Square className="h-3.5 w-3.5" /> : <Volume2 className="h-3.5 w-3.5" />}
            {speaking ? 'Stop Audio' : 'Listen (Audio Summary)'}
          </button>
        </div>
      </div>

      <div className={`mt-4 grid gap-4 ${expanded ? 'md:grid-cols-2' : 'md:grid-cols-12'}`}>
        <div className={expanded ? '' : 'md:col-span-7'}>
          <div className="border border-[#E2DDD3] bg-[#F7F4EE] p-4">
            <p className="text-sm leading-relaxed text-[#141413]">{activeText}</p>
          </div>
        </div>

        <div className={expanded ? '' : 'md:col-span-5'}>
          <div className="h-full border border-[#14532D]/25 bg-[#ECFDF5]/60 p-4">
            <div className="text-[11px] font-bold uppercase tracking-wider text-[#14532D]">
              Why This Matters To Your ₹10,000 Learning Budget
            </div>
            <p className="mt-1.5 text-xs leading-relaxed text-[#141413]">
              {explanation.rupee_10k_example}
            </p>
            <div className="mt-3 flex items-center gap-1.5 text-[11px] font-medium text-[#14532D]">
              <ShieldCheck className="h-3.5 w-3.5" />
              Compliance Scrubber Active ({explanation.compliance_rewrites} prohibited phrases rewritten)
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
