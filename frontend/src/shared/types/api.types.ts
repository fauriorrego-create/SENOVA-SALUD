export type ServiceAvailability =
  | 'operational'
  | 'degraded'
  | 'unavailable'
  | 'not_configured';

export interface ComponentStatus {
  status: ServiceAvailability;
  detail: string;
}

export interface HealthResponse {
  service: string;
  version: string;
  status: ServiceAvailability;
  api: ComponentStatus;
  database: ComponentStatus;
  labRules?: ComponentStatus;
  models: {
    xray: ComponentStatus;
    lab: ComponentStatus;
  };
  timestamp: string;
}

export interface ApiErrorResponse {
  code: string;
  message: string;
  details?: Record<string, unknown> | string[] | null;
}
