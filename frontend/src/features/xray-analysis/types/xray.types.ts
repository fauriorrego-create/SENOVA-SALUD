export type XrayWorkspaceStatus =
  | 'idle'
  | 'validating'
  | 'file_selected'
  | 'processing'
  | 'completed'
  | 'error'
  | 'service_unavailable';

export interface XrayTypeItem {
  id: number;
  name: string;
  description: string;
  status: string;
  code?: string;
  supportedPopulationGroups?: string[];
  automatedAnalysisAvailable?: boolean;
  populationScopeNote?: string | null;
}

export interface XrayFileMetadata {
  name: string;
  sizeBytes: number;
  mimeType: string;
  width: number;
  height: number;
}

export interface XrayFindingItem {
  id: string;
  label: string;
  description?: string;
  score: number;
  isCalibratedProbability?: boolean;
}

export interface XrayAnalysisResponse {
  xrayType: string;
  findings: XrayFindingItem[];
  summary: string;
  modelName: string;
  modelVersion: string;
  limitations: string[];
  disclaimer: string;
  analyzedAt: string;
  populationGroup?: string | null;
  populationGroupLabel?: string | null;
}
