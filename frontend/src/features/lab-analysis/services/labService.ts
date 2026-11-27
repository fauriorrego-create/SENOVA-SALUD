import { httpClient, normalizeApiError } from '../../../shared/services/httpClient';
import type {
  LabAnalysisRequestPayload,
  LabAnalysisResponse,
  LabTestDetail,
  LabTestSummary,
} from '../types/lab.types';

export async function fetchLabTests(signal?: AbortSignal): Promise<LabTestSummary[]> {
  try {
    const response = await httpClient.get<LabTestSummary[]>('/lab-results/tests', { signal });
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}

export async function fetchLabTestDetail(
  testId: number,
  signal?: AbortSignal
): Promise<LabTestDetail> {
  try {
    const response = await httpClient.get<LabTestDetail>(`/lab-results/tests/${testId}`, {
      signal,
    });
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}

export async function analyzeLabResults(
  payload: LabAnalysisRequestPayload,
  signal?: AbortSignal
): Promise<LabAnalysisResponse> {
  try {
    const response = await httpClient.post<LabAnalysisResponse>(
      '/lab-results/analyze',
      payload,
      {
        signal,
        headers: {
          'Content-Type': 'application/json',
        },
      }
    );
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}
