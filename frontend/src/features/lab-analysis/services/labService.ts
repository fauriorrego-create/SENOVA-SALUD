import { httpClient, normalizeApiError } from '../../../shared/services/httpClient';
import type {
  LabAnalysisRequestPayload,
  LabAnalysisResponse,
  LabDocumentExtractionResponse,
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

export async function extractLabDocument(params: {
  file?: File;
  rawText?: string;
  labTestId?: number | null;
  signal?: AbortSignal;
}): Promise<LabDocumentExtractionResponse> {
  const formData = new FormData();
  if (params.file) {
    formData.append('file', params.file);
  }
  if (params.rawText) {
    formData.append('raw_text', params.rawText);
  }
  if (params.labTestId) {
    formData.append('lab_test_id', String(params.labTestId));
  }

  try {
    const response = await httpClient.post<LabDocumentExtractionResponse>(
      '/lab-results/extract',
      formData,
      {
        signal: params.signal,
        timeout: 45000,
      }
    );
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}
