import { httpClient, normalizeApiError } from './httpClient';
import type { HealthResponse } from '../types/api.types';

export async function getSystemHealth(signal?: AbortSignal): Promise<HealthResponse> {
  try {
    const response = await httpClient.get<HealthResponse>('/health', { signal });
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}
