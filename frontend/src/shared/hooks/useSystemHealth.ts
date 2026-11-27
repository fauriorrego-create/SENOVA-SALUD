import { useCallback, useEffect, useState } from 'react';
import { getSystemHealth } from '../services/healthService';
import { ApiClientError } from '../services/httpClient';
import type { HealthResponse } from '../types/api.types';

export interface UseSystemHealthResult {
  health: HealthResponse | null;
  loading: boolean;
  error: ApiClientError | null;
  isReachable: boolean;
  refresh: () => void;
}

export function useSystemHealth(): UseSystemHealthResult {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<ApiClientError | null>(null);
  const [revision, setRevision] = useState<number>(0);

  const refresh = useCallback(() => {
    setRevision((current) => current + 1);
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    let isMounted = true;

    async function loadHealth() {
      setLoading(true);
      setError(null);
      try {
        const data = await getSystemHealth(controller.signal);
        if (isMounted) {
          setHealth(data);
        }
      } catch (err) {
        if (!isMounted) return;
        const normalized = err instanceof ApiClientError ? err : null;
        if (normalized?.isCanceled) return;
        setHealth(null);
        setError(
          normalized ??
            new ApiClientError({
              message: 'No fue posible verificar la disponibilidad del servicio.',
              statusCode: 0,
              code: 'HEALTH_CHECK_ERROR',
              isNetworkError: true,
            })
        );
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    }

    void loadHealth();

    return () => {
      isMounted = false;
      controller.abort();
    };
  }, [revision]);

  return {
    health,
    loading,
    error,
    isReachable: Boolean(health && health.api.status === 'operational'),
    refresh,
  };
}
