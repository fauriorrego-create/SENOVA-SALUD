import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useSystemHealth } from '../../../shared/hooks/useSystemHealth';
import { ApiClientError } from '../../../shared/services/httpClient';
import {
  classifyPopulationFromAge,
  type AgeUnit,
} from '../../../shared/utils/populationGroup';
import { analyzeXrayImage, fetchXrayTypes, validateXrayImage } from '../services/xrayService';
import type {
  XrayAnalysisResponse,
  XrayFileMetadata,
  XrayTypeItem,
  XrayWorkspaceStatus,
} from '../types/xray.types';
import { validateXrayFile } from '../validation/xrayValidation';

export function useXrayWorkspace() {
  const {
    health,
    loading: healthLoading,
    error: healthError,
    isReachable,
    refresh: refreshHealth,
  } = useSystemHealth();

  const [xrayTypes, setXrayTypes] = useState<XrayTypeItem[]>([]);
  const [catalogLoading, setCatalogLoading] = useState<boolean>(false);
  const [catalogUnavailableMessage, setCatalogUnavailableMessage] = useState<string | null>(null);
  const [selectedTypeId, setSelectedTypeId] = useState<string>('');

  const [ageValueRaw, setAgeValueRaw] = useState<string>('');
  const [ageUnit, setAgeUnit] = useState<AgeUnit>('years');

  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [fileMetadata, setFileMetadata] = useState<XrayFileMetadata | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);

  const [status, setStatus] = useState<XrayWorkspaceStatus>('idle');
  const [analysisResult, setAnalysisResult] = useState<XrayAnalysisResponse | null>(null);
  const [analysisError, setAnalysisError] = useState<string | null>(null);
  const [loadingDemoSample, setLoadingDemoSample] = useState<string | null>(null);

  const previewUrlRef = useRef<string | null>(null);
  const analyzeAbortRef = useRef<AbortController | null>(null);

  const revokePreview = useCallback(() => {
    if (previewUrlRef.current) {
      URL.revokeObjectURL(previewUrlRef.current);
      previewUrlRef.current = null;
    }
  }, []);

  useEffect(() => {
    return () => {
      analyzeAbortRef.current?.abort();
      revokePreview();
    };
  }, [revokePreview]);

  const loadCatalog = useCallback(async (signal?: AbortSignal) => {
    setCatalogLoading(true);
    setCatalogUnavailableMessage(null);
    try {
      const types = await fetchXrayTypes(signal);
      setXrayTypes(types);
      if (types.length === 0) {
        setCatalogUnavailableMessage(
          'Aún no hay tipos de radiografías publicados en el catálogo del servidor.'
        );
      }
    } catch (err) {
      const apiErr = err instanceof ApiClientError ? err : null;
      if (apiErr?.isCanceled) return;
      setXrayTypes([]);
      setCatalogUnavailableMessage(
        apiErr?.statusCode === 404 || apiErr?.statusCode === 503
          ? 'El catálogo de tipos de radiografías aún no está disponible en el servidor.'
          : apiErr?.message || 'No fue posible consultar el catálogo de radiografías.'
      );
    } finally {
      setCatalogLoading(false);
    }
  }, []);

  const isDatabaseOperational = health?.database.status === 'operational';

  useEffect(() => {
    if (!isReachable) {
      setXrayTypes([]);
      return;
    }
    if (!isDatabaseOperational) {
      setXrayTypes([]);
      setCatalogUnavailableMessage(
        health?.database.detail ||
          'El catálogo de radiografías requiere conexión activa con la base de datos PostgreSQL (Supabase).'
      );
      return;
    }
    const controller = new AbortController();
    void loadCatalog(controller.signal);
    return () => controller.abort();
  }, [health?.database.detail, isDatabaseOperational, isReachable, loadCatalog]);

  const ageCheck = useMemo(
    () => classifyPopulationFromAge(ageValueRaw, ageUnit),
    [ageUnit, ageValueRaw]
  );
  const populationProfile = ageCheck.profile ?? null;

  const selectedXrayType = useMemo(
    () => xrayTypes.find((item) => String(item.id) === selectedTypeId) ?? null,
    [selectedTypeId, xrayTypes]
  );

  // Auto-select default study type once catalog arrives if a radiograph is already loaded
  useEffect(() => {
    if (xrayTypes.length === 0 || selectedTypeId || !file) return;
    if (populationProfile?.group === 'newborn') {
      const neo = xrayTypes.find((t) => t.code === 'chest_neonatal');
      if (neo) {
        setSelectedTypeId(String(neo.id));
        return;
      }
    }
    if (populationProfile?.group === 'child' || populationProfile?.group === 'adolescent') {
      const ped = xrayTypes.find((t) => t.code === 'chest_pediatric');
      if (ped) {
        setSelectedTypeId(String(ped.id));
        return;
      }
    }
    const pa = xrayTypes.find((t) => t.code === 'chest_pa' || t.name.toUpperCase().includes('PA'));
    setSelectedTypeId(String((pa ?? xrayTypes[0]).id));
  }, [file, populationProfile?.group, selectedTypeId, xrayTypes]);

  // Auto-suggest appropriate study type when user enters a neonatal/pediatric/adult age
  const handleAgeValueChange = useCallback(
    (nextRaw: string) => {
      setAgeValueRaw(nextRaw);
      setAnalysisError(null);
      const checked = classifyPopulationFromAge(nextRaw, ageUnit);
      if (checked.profile && !checked.profile.supportsXrayAi) {
        setAnalysisResult(null);
        setStatus((prev) => (prev === 'completed' || prev === 'error' ? (file ? 'file_selected' : 'idle') : prev));
      }
      if (!checked.profile || xrayTypes.length === 0) return;
      const grp = checked.profile.group;
      if (grp === 'newborn') {
        const neo = xrayTypes.find((t) => t.code === 'chest_neonatal');
        if (neo) setSelectedTypeId(String(neo.id));
      } else if (grp === 'child' || grp === 'adolescent') {
        const ped = xrayTypes.find((t) => t.code === 'chest_pediatric');
        if (ped) setSelectedTypeId(String(ped.id));
      } else {
        const current = xrayTypes.find((t) => String(t.id) === selectedTypeId);
        if (!current || current.automatedAnalysisAvailable === false) {
          const pa = xrayTypes.find((t) => t.code === 'chest_pa' || t.name.toUpperCase().includes('PA'));
          if (pa) setSelectedTypeId(String(pa.id));
        }
      }
    },
    [ageUnit, file, selectedTypeId, xrayTypes]
  );

  const handleAgeUnitChange = useCallback(
    (nextUnit: AgeUnit) => {
      setAgeUnit(nextUnit);
      setAnalysisError(null);
      const checked = classifyPopulationFromAge(ageValueRaw, nextUnit);
      if (checked.profile && !checked.profile.supportsXrayAi) {
        setAnalysisResult(null);
        setStatus((prev) => (prev === 'completed' || prev === 'error' ? (file ? 'file_selected' : 'idle') : prev));
      }
      if (!checked.profile || xrayTypes.length === 0) return;
      const grp = checked.profile.group;
      if (grp === 'newborn') {
        const neo = xrayTypes.find((t) => t.code === 'chest_neonatal');
        if (neo) setSelectedTypeId(String(neo.id));
      } else if (grp === 'child' || grp === 'adolescent') {
        const ped = xrayTypes.find((t) => t.code === 'chest_pediatric');
        if (ped) setSelectedTypeId(String(ped.id));
      }
    },
    [ageValueRaw, file, xrayTypes]
  );

  const handleSelectType = useCallback(
    (nextId: string) => {
      setSelectedTypeId(nextId);
      setAnalysisError(null);
      const chosen = xrayTypes.find((t) => String(t.id) === nextId);
      if (chosen && chosen.automatedAnalysisAvailable === false) {
        setAnalysisResult(null);
        setStatus((prev) => (prev === 'completed' || prev === 'error' ? (file ? 'file_selected' : 'idle') : prev));
      }
    },
    [file, xrayTypes]
  );

  const isModelOperational = health?.models.xray.status === 'operational';
  const isCatalogAvailable = xrayTypes.length > 0;
  const isAnalysisServiceReady = isReachable && isModelOperational && isCatalogAvailable;

  const isPopulationSupportedForAi = useMemo(() => {
    if (selectedXrayType && selectedXrayType.automatedAnalysisAvailable === false) {
      return false;
    }
    if (populationProfile && !populationProfile.supportsXrayAi) {
      return false;
    }
    return true;
  }, [populationProfile, selectedXrayType]);

  const selectFile = useCallback(
    async (incomingFile: File) => {
      analyzeAbortRef.current?.abort();
      setValidationError(null);
      setAnalysisError(null);
      setAnalysisResult(null);
      setStatus('validating');

      const candidateUrl = URL.createObjectURL(incomingFile);
      const validation = await validateXrayFile(incomingFile, candidateUrl);

      if (!validation.valid || !validation.dimensions) {
        URL.revokeObjectURL(candidateUrl);
        setValidationError(
          validation.error ?? 'La imagen seleccionada no cumple las validaciones requeridas.'
        );
        setStatus(file ? 'file_selected' : 'error');
        return;
      }

      // When backend is reachable, run fast Stage-1 radiographic & thoracic anatomy verification
      // so B&W landscapes, B&W portraits, documents, and non-chest scenes are rejected immediately.
      if (isReachable && import.meta.env.MODE !== 'test') {
        try {
          const remoteCheck = await validateXrayImage({ file: incomingFile });
          if (!remoteCheck.valid) {
            URL.revokeObjectURL(candidateUrl);
            setValidationError(
              remoteCheck.message ||
                'La imagen cargada no corresponde a una radiografía frontal de tórax válida.'
            );
            setStatus(file ? 'file_selected' : 'error');
            return;
          }
        } catch (err) {
          const apiErr = err instanceof ApiClientError ? err : null;
          if (apiErr && !apiErr.isCanceled && !apiErr.isNetworkError && apiErr.statusCode >= 400 && apiErr.statusCode < 500) {
            URL.revokeObjectURL(candidateUrl);
            setValidationError(
              apiErr.message ||
                'La imagen cargada no corresponde a una radiografía frontal de tórax válida.'
            );
            setStatus(file ? 'file_selected' : 'error');
            return;
          }
        }
      }

      revokePreview();
      previewUrlRef.current = candidateUrl;
      setFile(incomingFile);
      setPreviewUrl(candidateUrl);
      const inferredMime =
        incomingFile.type ||
        (incomingFile.name.toLowerCase().endsWith('.png') ? 'image/png' : 'image/jpeg');
      setFileMetadata({
        name: incomingFile.name,
        sizeBytes: incomingFile.size,
        mimeType: inferredMime,
        width: validation.dimensions.width,
        height: validation.dimensions.height,
      });
      setStatus('file_selected');
    },
    [file, isReachable, revokePreview]
  );

  const clearFile = useCallback(() => {
    analyzeAbortRef.current?.abort();
    revokePreview();
    setFile(null);
    setPreviewUrl(null);
    setFileMetadata(null);
    setValidationError(null);
    setAnalysisError(null);
    setAnalysisResult(null);
    setStatus('idle');
  }, [revokePreview]);

  const resetWorkspace = useCallback(() => {
    clearFile();
    setSelectedTypeId('');
    setAgeValueRaw('');
    setAgeUnit('years');
  }, [clearFile]);

  const loadDemoSample = useCallback(
    async (samplePath: string, filename: string) => {
      setLoadingDemoSample(filename);
      setValidationError(null);
      setAnalysisError(null);
      try {
        const res = await fetch(samplePath);
        const contentType = res.headers.get('content-type') ?? '';
        if (!res.ok || (contentType && !contentType.toLowerCase().startsWith('image/'))) {
          throw new Error('No fue posible cargar la imagen pública de demostración.');
        }
        const blob = await res.blob();
        const demoFile = new File([blob], filename, { type: blob.type || 'image/png' });
        await selectFile(demoFile);
        if (!ageValueRaw) {
          setAgeValueRaw('52');
          setAgeUnit('years');
        }
        if (xrayTypes.length > 0) {
          const current = xrayTypes.find((item) => String(item.id) === selectedTypeId);
          if (!current || current.automatedAnalysisAvailable === false) {
            const paType = xrayTypes.find(
              (item) => item.code === 'chest_pa' || item.name.toUpperCase().includes('PA')
            );
            setSelectedTypeId(String((paType ?? xrayTypes[0]).id));
          }
        }
      } catch (err) {
        setValidationError(
          err instanceof Error
            ? err.message
            : 'No fue posible cargar la imagen pública de demostración.'
        );
      } finally {
        setLoadingDemoSample(null);
      }
    },
    [ageValueRaw, selectFile, selectedTypeId, xrayTypes]
  );

  const analyze = useCallback(async () => {
    if (!file) {
      setValidationError('Seleccione una radiografía válida antes de iniciar el análisis.');
      return;
    }

    if (ageCheck.error) {
      setValidationError(ageCheck.error);
      return;
    }

    if (!isPopulationSupportedForAi) {
      setAnalysisError(
        'El análisis automatizado con DenseNet-121 no está disponible para población neonatal, infantil o adolescente. Puede continuar inspeccionando la imagen en el visor clínico.'
      );
      return;
    }

    if (!isAnalysisServiceReady) {
      setStatus('service_unavailable');
      setAnalysisError(
        'El servicio de análisis radiográfico no se encuentra disponible en este momento.'
      );
      return;
    }

    if (!selectedTypeId) {
      setValidationError('Seleccione el tipo de radiografía antes de iniciar el análisis.');
      return;
    }

    analyzeAbortRef.current?.abort();
    const controller = new AbortController();
    analyzeAbortRef.current = controller;

    setValidationError(null);
    setAnalysisError(null);
    setAnalysisResult(null);
    setStatus('processing');

    try {
      const response = await analyzeXrayImage({
        file,
        xrayTypeId: Number(selectedTypeId),
        ageValue: ageCheck.numericValue,
        ageUnit: ageCheck.numericValue !== undefined ? ageUnit : undefined,
        signal: controller.signal,
      });
      setAnalysisResult(response);
      setStatus('completed');
    } catch (err) {
      const apiErr = err instanceof ApiClientError ? err : null;
      if (apiErr?.isCanceled) return;
      if (apiErr && (apiErr.statusCode === 503 || apiErr.isNetworkError)) {
        setStatus('service_unavailable');
      } else {
        setStatus('error');
      }
      setAnalysisError(
        apiErr?.message ?? 'No fue posible completar el análisis de la radiografía.'
      );
    }
  }, [
    ageCheck.error,
    ageCheck.numericValue,
    ageUnit,
    file,
    isAnalysisServiceReady,
    isPopulationSupportedForAi,
    selectedTypeId,
  ]);

  const refreshAll = useCallback(() => {
    refreshHealth();
    if (isReachable && isDatabaseOperational) {
      void loadCatalog();
    }
  }, [isDatabaseOperational, isReachable, loadCatalog, refreshHealth]);

  const effectiveStatus: XrayWorkspaceStatus =
    status === 'idle' && !healthLoading && !isReachable ? 'service_unavailable' : status;

  return {
    health,
    healthLoading,
    healthError,
    isReachable,
    isModelOperational,
    isCatalogAvailable,
    isAnalysisServiceReady,
    isPopulationSupportedForAi,
    xrayTypes,
    selectedXrayType,
    catalogLoading,
    catalogUnavailableMessage,
    selectedTypeId,
    setSelectedTypeId: handleSelectType,
    ageValueRaw,
    ageUnit,
    ageValidation: ageCheck,
    populationProfile,
    setAgeValueRaw: handleAgeValueChange,
    setAgeUnit: handleAgeUnitChange,
    file,
    previewUrl,
    fileMetadata,
    validationError,
    status: effectiveStatus,
    analysisResult,
    analysisError,
    selectFile,
    loadDemoSample,
    loadingDemoSample,
    clearFile,
    resetWorkspace,
    analyze,
    refreshAll,
  };
}
