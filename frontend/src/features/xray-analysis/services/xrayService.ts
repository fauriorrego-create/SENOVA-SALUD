import { httpClient, normalizeApiError } from '../../../shared/services/httpClient';
import type { AgeUnit } from '../../../shared/utils/populationGroup';
import type { XrayAnalysisResponse, XrayTypeItem } from '../types/xray.types';

export async function fetchXrayTypes(signal?: AbortSignal): Promise<XrayTypeItem[]> {
  try {
    const response = await httpClient.get<XrayTypeItem[]>('/xray/types', { signal });
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}

export interface XrayValidationResponse {
  valid: boolean;
  width: number | null;
  height: number | null;
  format: string | null;
  code?: string | null;
  message: string;
}

export async function validateXrayImage(params: {
  file: File;
  signal?: AbortSignal;
}): Promise<XrayValidationResponse> {
  const formData = new FormData();
  formData.append('file', params.file);

  try {
    const response = await httpClient.post<XrayValidationResponse>('/xray/validate', formData, {
      signal: params.signal,
      timeout: 30000,
    });
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}

export async function analyzeXrayImage(params: {
  file: File;
  xrayTypeId: number;
  ageValue?: number;
  ageUnit?: AgeUnit;
  signal?: AbortSignal;
}): Promise<XrayAnalysisResponse> {
  const formData = new FormData();
  formData.append('file', params.file);
  formData.append('xray_type_id', String(params.xrayTypeId));
  if (params.ageValue !== undefined) {
    formData.append('age_value', String(params.ageValue));
    formData.append('age_unit', params.ageUnit ?? 'years');
  }

  try {
    const response = await httpClient.post<XrayAnalysisResponse>('/xray/analyze', formData, {
      signal: params.signal,
      timeout: 95000,
    });
    return response.data;
  } catch (error) {
    throw normalizeApiError(error);
  }
}
