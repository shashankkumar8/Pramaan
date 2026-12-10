import type { AnalyzeRequest, AnalyzeResponse, PresetsResponse } from './types';

const API_BASE = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '') || '';

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers || {}),
    },
    ...init,
  });
  if (!resp.ok) {
    const errText = await resp.text();
    throw new Error(`API ${resp.status}: ${errText || resp.statusText}`);
  }
  return resp.json() as Promise<T>;
}

export function fetchPresets(): Promise<PresetsResponse> {
  return requestJson<PresetsResponse>('/api/presets');
}

export function runAnalysis(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
  return requestJson<AnalyzeResponse>('/api/analyze', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function runShock(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
  return requestJson<AnalyzeResponse>('/api/shock', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function resetPaperPortfolio(): Promise<{ status: string; virtual_capital_inr: number }> {
  return requestJson('/api/portfolio/reset', {
    method: 'POST',
  });
}

export function getSourceDownloadUrl(): string {
  return `${API_BASE}/api/download-source`;
}
