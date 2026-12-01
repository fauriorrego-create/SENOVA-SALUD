const DEFAULT_API_BASE_URL = 'http://127.0.0.1:8000';

export function normalizeApiBaseUrl(rawUrl?: string): string {
  const cleaned = (rawUrl ?? '')
    .trim()
    .replace(/^['"]+|['"]+$/g, '')
    .replace(/\/+$/, '')
    .replace(/\/api\/v1$/i, '');

  return cleaned || DEFAULT_API_BASE_URL;
}

export const ENV = {
  API_BASE_URL: normalizeApiBaseUrl(import.meta.env.VITE_API_BASE_URL),
} as const;
