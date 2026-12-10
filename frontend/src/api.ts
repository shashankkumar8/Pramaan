import type { AnalyzeRequest, AnalyzeResponse, PresetsResponse } from './types';

const API_BASE = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '') || '';
const SESSION_KEY = 'pramaan.browser-session.v1';
let volatileSessionId = '';

function createSessionId(): string {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID();
  }
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = Math.random() * 16 | 0;
    return (c === 'x' ? r : (r & 0x3 | 0x8)).toString(16);
  });
}

function getBrowserSessionId(): string {
  if (typeof window === 'undefined') return '00000000-0000-4000-8000-000000000000';
  try {
    let id = window.sessionStorage.getItem(SESSION_KEY);
    if (!id) {
      id = createSessionId();
      window.sessionStorage.setItem(SESSION_KEY, id);
    }
    return id;
  } catch {
    // Storage can be disabled in private or hardened browser contexts. Keep a
    // per-page random session rather than falling back to a shared constant.
    if (!volatileSessionId) volatileSessionId = createSessionId();
    return volatileSessionId;
  }
}

async function requestJson<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set('Content-Type', 'application/json');
  headers.set('X-Pramaan-Session', getBrowserSessionId());
  const resp = await fetch(`${API_BASE}${path}`, { ...init, headers, credentials: 'same-origin' });
  if (!resp.ok) {
    const errText = await resp.text();
    throw new Error(`Request failed (${resp.status}): ${errText || resp.statusText}`);
  }
  return resp.json() as Promise<T>;
}

export function fetchPresets(): Promise<PresetsResponse> {
  return requestJson<PresetsResponse>('/api/presets');
}

export function runAnalysis(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
  return requestJson<AnalyzeResponse>('/api/analyze', { method: 'POST', body: JSON.stringify(payload) });
}

export function runShock(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
  return requestJson<AnalyzeResponse>('/api/shock', { method: 'POST', body: JSON.stringify(payload) });
}

export function resetPaperPortfolio(): Promise<{ status: string; virtual_capital_inr: number }> {
  return requestJson('/api/portfolio/reset', { method: 'POST' });
}

export function getSourceDownloadUrl(): string {
  return `${API_BASE}/api/download-source`;
}
