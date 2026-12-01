import axios, { AxiosError } from 'axios';
import { ENV } from '../config/env';
import type { ApiErrorResponse } from '../types/api.types';

export class ApiClientError extends Error {
  public readonly statusCode: number;
  public readonly code: string;
  public readonly details?: Record<string, unknown> | string[] | null;
  public readonly isCanceled: boolean;
  public readonly isNetworkError: boolean;

  constructor(params: {
    message: string;
    statusCode: number;
    code: string;
    details?: Record<string, unknown> | string[] | null;
    isCanceled?: boolean;
    isNetworkError?: boolean;
  }) {
    super(params.message);
    this.name = 'ApiClientError';
    this.statusCode = params.statusCode;
    this.code = params.code;
    this.details = params.details ?? null;
    this.isCanceled = params.isCanceled ?? false;
    this.isNetworkError = params.isNetworkError ?? false;
  }
}

export const httpClient = axios.create({
  baseURL: `${ENV.API_BASE_URL}/api/v1`,
  timeout: 65000,
  headers: {
    Accept: 'application/json',
  },
});

export function normalizeApiError(error: unknown): ApiClientError {
  if (error instanceof ApiClientError) {
    return error;
  }

  if (axios.isCancel(error)) {
    return new ApiClientError({
      message: 'La solicitud fue cancelada.',
      statusCode: 0,
      code: 'REQUEST_CANCELED',
      isCanceled: true,
    });
  }

  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<Partial<ApiErrorResponse>>;
    if (!axiosError.response) {
      const isTimeout =
        axiosError.code === 'ECONNABORTED' ||
        /timeout/i.test(axiosError.message ?? '');
      return new ApiClientError({
        message: isTimeout
          ? 'El servidor tardó demasiado en responder (puede estar iniciando en la nube). Espere unos segundos e intente nuevamente.'
          : 'No fue posible conectar con el servidor de análisis. Verifique que el servicio se encuentre en ejecución y con CORS habilitado.',
        statusCode: 0,
        code: isTimeout ? 'REQUEST_TIMEOUT' : 'NETWORK_UNAVAILABLE',
        isNetworkError: true,
      });
    }

    const status = axiosError.response.status;
    const data = axiosError.response.data;

    const fallbackMessages: Record<number, string> = {
      400: 'La solicitud enviada no es compatible con el servicio.',
      404: 'El servicio solicitado aún no se encuentra habilitado en el servidor.',
      413: 'El archivo supera el tamaño máximo permitido.',
      415: 'El formato del archivo no es compatible.',
      422: 'Los datos ingresados presentan errores de validación.',
      429: 'Se recibieron demasiadas solicitudes. Espere unos instantes e intente de nuevo.',
      500: 'Ocurrió un error interno controlado al procesar la solicitud.',
      502: 'El servidor se está iniciando o reiniciando temporalmente. Espere unos segundos e intente de nuevo.',
      503: 'El servicio de análisis o el catálogo requerido no está disponible temporalmente.',
      504: 'El servidor tardó demasiado en completar la operación. Intente nuevamente en unos segundos.',
    };

    return new ApiClientError({
      message: data?.message || fallbackMessages[status] || 'Error inesperado al consultar el servidor.',
      statusCode: status,
      code: data?.code || `HTTP_${status}`,
      details: data?.details ?? null,
    });
  }

  return new ApiClientError({
    message: 'Ocurrió un error inesperado al procesar la operación.',
    statusCode: 0,
    code: 'UNKNOWN_ERROR',
  });
}
