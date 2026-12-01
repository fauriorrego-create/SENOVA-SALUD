import { ApiClientError, httpClient, normalizeApiError } from './httpClient';
import type { HealthResponse } from '../types/api.types';

let inFlightHealthRequest: Promise<HealthResponse> | null = null;

function raceWithAbort<T>(promise: Promise<T>, signal?: AbortSignal): Promise<T> {
  if (!signal) {
    return promise;
  }
  if (signal.aborted) {
    return Promise.reject(
      new ApiClientError({
        message: 'La solicitud fue cancelada.',
        statusCode: 0,
        code: 'REQUEST_CANCELED',
        isCanceled: true,
      })
    );
  }
  return new Promise<T>((resolve, reject) => {
    const onAbort = () => {
      reject(
        new ApiClientError({
          message: 'La solicitud fue cancelada.',
          statusCode: 0,
          code: 'REQUEST_CANCELED',
          isCanceled: true,
        })
      );
    };
    signal.addEventListener('abort', onAbort, { once: true });
    promise.then(
      (value) => {
        signal.removeEventListener('abort', onAbort);
        resolve(value);
      },
      (err) => {
        signal.removeEventListener('abort', onAbort);
        reject(err);
      }
    );
  });
}

export async function getSystemHealth(signal?: AbortSignal): Promise<HealthResponse> {
  if (!inFlightHealthRequest) {
    inFlightHealthRequest = httpClient
      .get<HealthResponse>('/health')
      .then((response) => response.data)
      .catch((error) => {
        throw normalizeApiError(error);
      })
      .finally(() => {
        inFlightHealthRequest = null;
      });
  }
  return raceWithAbort(inFlightHealthRequest, signal);
}
