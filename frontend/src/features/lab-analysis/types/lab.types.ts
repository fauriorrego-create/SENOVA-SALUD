import type { AgeUnit } from '../../../shared/utils/populationGroup';

export type LabWorkspaceStatus =
  | 'idle'
  | 'loading_catalog'
  | 'loading_test'
  | 'ready'
  | 'processing'
  | 'completed'
  | 'error'
  | 'service_unavailable';

export type LabValueClassification = 'low' | 'normal' | 'high' | 'indeterminate';

export interface LabTestSummary {
  id: number;
  name: string;
  description: string;
  status: string;
}

export interface LabReferenceRange {
  id: number;
  minValue: number | null;
  maxValue: number;
  context: string;
  source: string;
  version: string;
  methodologyNote?: string | null;
}

export interface LabParameterDefinition {
  id: number;
  name: string;
  unit: string;
  allowedUnits?: string[];
  required?: boolean;
  allowNegative?: boolean;
  referenceRanges: LabReferenceRange[];
}

export interface LabTestDetail extends LabTestSummary {
  contexts: string[];
  parameters: LabParameterDefinition[];
  supportsAgeContext?: boolean;
  ageMin?: number;
  ageMax?: number;
  ageMlMin?: number;
  ageMlMaxUncensored?: number;
}

export interface LabParameterInputValue {
  rawValue: string;
  unit: string;
}

export interface LabFieldValidation {
  error?: string;
  advisory?: string;
  numericValue?: number;
}

export interface LabAnalysisRequestPayload {
  lab_test_id: number;
  context: string | null;
  age_years?: number | null;
  age_value?: number | null;
  age_unit?: AgeUnit | null;
  include_experimental_ml_demo?: boolean;
  parameters: Array<{
    parameter_id: number;
    value: number;
    unit: string;
  }>;
}

export interface LabAcademicDemoPreset {
  id: string;
  title: string;
  subtitle: string;
  contextKeyword: 'masculino' | 'femenino';
  ageYears: number;
  valuesByParameterKeyword: {
    glucosa: number;
    colesterol: number;
    trigliceridos: number;
    creatinina: number;
  };
}

export interface LabRulesDemoPreset {
  id: string;
  title: string;
  populationTag: string;
  subtitle: string;
  testKeyword: 'hemograma' | 'metab';
  contextMatch: string;
  ageValue: number;
  ageUnit: AgeUnit;
  valuesByKeyword: Record<string, number>;
}

export interface LabMLAssessment {
  status: string;
  modelName: string;
  modelVersion: string;
  probability: number | null;
  calibrated: boolean;
  threshold: number | null;
  patternLabel: string;
  summary: string;
  limitations: string[];
  disclaimer: string;
}

export interface LabAnalyzedParameterResult {
  parameterId: number;
  parameterName: string;
  enteredValue: number;
  unit: string;
  referenceMin: number | null;
  referenceMax: number | null;
  referenceContext: string | null;
  referenceSource: string | null;
  classification: LabValueClassification;
  observation: string;
}

export interface LabAnalysisResponse {
  testName: string;
  context: string | null;
  summary: string;
  parameters: LabAnalyzedParameterResult[];
  observations: string[];
  limitations: string[];
  methodVersion: string;
  disclaimer: string;
  analyzedAt: string;
  mlAssessment?: LabMLAssessment | null;
  populationGroup?: string | null;
  populationGroupLabel?: string | null;
}

export interface ExtractedLabParameter {
  parameterId: number;
  parameterName: string;
  value: number;
  unit: string;
  rawValue: string;
  rawUnit?: string | null;
  convertedUnit: boolean;
  conversionNote?: string | null;
}

export interface LabDocumentExtractionResponse {
  detectedTestId: number | null;
  detectedTestName: string | null;
  detectedContext: string | null;
  detectedAgeValue: number | null;
  detectedAgeUnit: AgeUnit | null;
  detectedSex: 'male' | 'female' | null;
  detectedFasting: boolean;
  extractedParameters: ExtractedLabParameter[];
  missingRequiredParameters: string[];
  warnings: string[];
  sourceType: string;
}
