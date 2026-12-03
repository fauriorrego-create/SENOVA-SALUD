import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useSystemHealth } from '../../../shared/hooks/useSystemHealth';
import { ApiClientError } from '../../../shared/services/httpClient';
import {
  classifyPopulationFromAge,
  matchBestLabContext,
  type AgeUnit,
} from '../../../shared/utils/populationGroup';
import {
  analyzeLabResults,
  extractLabDocument,
  fetchLabTestDetail,
  fetchLabTests,
} from '../services/labService';
import { extractTextFromLabImage } from '../services/labOcrService';
import type {
  LabAcademicDemoPreset,
  LabAnalysisResponse,
  LabDocumentExtractionResponse,
  LabParameterInputValue,
  LabRulesDemoPreset,
  LabTestDetail,
  LabTestSummary,
  LabWorkspaceStatus,
} from '../types/lab.types';
import { validateLabForm } from '../validation/labValidation';

function buildInitialInputs(detail: LabTestDetail): Record<number, LabParameterInputValue> {
  const map: Record<number, LabParameterInputValue> = {};
  for (const param of detail.parameters) {
    map[param.id] = { rawValue: '', unit: param.unit };
  }
  return map;
}

export function useLabWorkspace() {
  const {
    health,
    loading: healthLoading,
    isReachable,
    refresh: refreshHealth,
  } = useSystemHealth();

  const [tests, setTests] = useState<LabTestSummary[]>([]);
  const [catalogLoading, setCatalogLoading] = useState<boolean>(false);
  const [catalogError, setCatalogError] = useState<string | null>(null);

  const [selectedTestId, setSelectedTestId] = useState<number | null>(null);
  const [testDetail, setTestDetail] = useState<LabTestDetail | null>(null);
  const [testDetailLoading, setTestDetailLoading] = useState<boolean>(false);

  const [selectedContext, setSelectedContext] = useState<string>('');
  const [ageYearsRaw, setAgeYearsRaw] = useState<string>('');
  const [ageUnit, setAgeUnit] = useState<AgeUnit>('years');
  const [ageTouched, setAgeTouched] = useState<boolean>(false);
  const [inputs, setInputs] = useState<Record<number, LabParameterInputValue>>({});
  const [touchedFields, setTouchedFields] = useState<Record<number, boolean>>({});
  const [submitAttempted, setSubmitAttempted] = useState<boolean>(false);

  const [status, setStatus] = useState<LabWorkspaceStatus>('idle');
  const [analysisResult, setAnalysisResult] = useState<LabAnalysisResponse | null>(null);
  const [analysisError, setAnalysisError] = useState<string | null>(null);
  const [activeDemoPresetId, setActiveDemoPresetId] = useState<string | null>(null);

  const [extractingDocument, setExtractingDocument] = useState<boolean>(false);
  const [extractionProgress, setExtractionProgress] = useState<string | null>(null);
  const [extractionProgressPercent, setExtractionProgressPercent] = useState<number | null>(null);
  const [extractionResult, setExtractionResult] = useState<LabDocumentExtractionResponse | null>(null);
  const [extractionError, setExtractionError] = useState<string | null>(null);
  const [extractedFileName, setExtractedFileName] = useState<string | null>(null);

  const detailAbortRef = useRef<AbortController | null>(null);
  const analyzeAbortRef = useRef<AbortController | null>(null);
  const extractAbortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    return () => {
      detailAbortRef.current?.abort();
      analyzeAbortRef.current?.abort();
      extractAbortRef.current?.abort();
    };
  }, []);

  const loadCatalog = useCallback(async (signal?: AbortSignal) => {
    setCatalogLoading(true);
    setCatalogError(null);
    setStatus('loading_catalog');
    try {
      const items = await fetchLabTests(signal);
      setTests(items);
      if (items.length === 0) {
        setCatalogError(
          'Aún no existen pruebas de laboratorio habilitadas en el catálogo del servidor.'
        );
        setStatus('service_unavailable');
      } else {
        setStatus('idle');
      }
    } catch (err) {
      const apiErr = err instanceof ApiClientError ? err : null;
      if (apiErr?.isCanceled) return;
      setTests([]);
      setCatalogError(
        apiErr?.statusCode === 404 || apiErr?.statusCode === 503
          ? 'El catálogo de pruebas de laboratorio aún no se encuentra disponible en el servidor.'
          : apiErr?.message || 'No fue posible consultar las pruebas de laboratorio.'
      );
      setStatus('service_unavailable');
    } finally {
      setCatalogLoading(false);
    }
  }, []);

  const isDatabaseOperational = health?.database.status === 'operational';

  useEffect(() => {
    if (!isReachable) {
      setTests([]);
      setTestDetail(null);
      setSelectedTestId(null);
      return;
    }
    if (!isDatabaseOperational) {
      setTests([]);
      setTestDetail(null);
      setSelectedTestId(null);
      setCatalogError(
        health?.database.detail ||
          'El catálogo de pruebas de laboratorio requiere conexión activa con la base de datos PostgreSQL (Supabase).'
      );
      setStatus('service_unavailable');
      return;
    }
    const controller = new AbortController();
    void loadCatalog(controller.signal);
    return () => controller.abort();
  }, [health?.database.detail, isDatabaseOperational, isReachable, loadCatalog]);

  const selectTest = useCallback(async (testId: number) => {
    detailAbortRef.current?.abort();
    analyzeAbortRef.current?.abort();
    const controller = new AbortController();
    detailAbortRef.current = controller;

    setSelectedTestId(testId);
    setTestDetail(null);
    setTestDetailLoading(true);
    setAnalysisResult(null);
    setAnalysisError(null);
    setSubmitAttempted(false);
    setTouchedFields({});
    setAgeYearsRaw('');
    setAgeUnit('years');
    setAgeTouched(false);
    setActiveDemoPresetId(null);
    setStatus('loading_test');

    try {
      const detail = await fetchLabTestDetail(testId, controller.signal);
      setTestDetail(detail);
      const defaultAdult =
        detail.contexts.find(
          (ctx) => ctx.toLowerCase().includes('adulto') && !ctx.toLowerCase().includes('mayor')
        ) ??
        detail.contexts[0] ??
        '';
      setSelectedContext(defaultAdult);
      setInputs(buildInitialInputs(detail));
      setStatus('ready');
    } catch (err) {
      const apiErr = err instanceof ApiClientError ? err : null;
      if (apiErr?.isCanceled) return;
      setAnalysisError(
        apiErr?.message || 'No fue posible cargar los parámetros de la prueba seleccionada.'
      );
      setStatus('error');
    } finally {
      setTestDetailLoading(false);
    }
  }, []);

  const updateParameterValue = useCallback((parameterId: number, rawValue: string) => {
    setInputs((prev) => ({
      ...prev,
      [parameterId]: {
        rawValue,
        unit: prev[parameterId]?.unit ?? '',
      },
    }));
    setTouchedFields((prev) => ({ ...prev, [parameterId]: true }));
    setAnalysisError(null);
  }, []);

  const updateParameterUnit = useCallback((parameterId: number, unit: string) => {
    setInputs((prev) => ({
      ...prev,
      [parameterId]: {
        rawValue: prev[parameterId]?.rawValue ?? '',
        unit,
      },
    }));
    setTouchedFields((prev) => ({ ...prev, [parameterId]: true }));
    setAnalysisError(null);
  }, []);

  const updateAgeYears = useCallback(
    (rawValue: string) => {
      setAgeYearsRaw(rawValue);
      setAgeTouched(true);
      setAnalysisError(null);
      if (!testDetail) return;
      const checked = classifyPopulationFromAge(rawValue, ageUnit);
      if (checked.profile) {
        const matched = matchBestLabContext(testDetail.contexts, checked.profile, selectedContext);
        if (matched) {
          setSelectedContext(matched);
        }
      }
    },
    [ageUnit, selectedContext, testDetail]
  );

  const updateAgeUnit = useCallback(
    (nextUnit: AgeUnit) => {
      setAgeUnit(nextUnit);
      setAnalysisError(null);
      if (!testDetail || !ageYearsRaw.trim()) return;
      const checked = classifyPopulationFromAge(ageYearsRaw, nextUnit);
      if (checked.profile) {
        const matched = matchBestLabContext(testDetail.contexts, checked.profile, selectedContext);
        if (matched) {
          setSelectedContext(matched);
        }
      }
    },
    [ageYearsRaw, selectedContext, testDetail]
  );

  const validation = useMemo(() => {
    if (!testDetail) {
      return {
        isValid: false,
        contextError: null,
        ageValidation: {},
        fieldValidations: {},
      };
    }
    return validateLabForm(testDetail, inputs, selectedContext, ageYearsRaw, false, ageUnit);
  }, [ageUnit, ageYearsRaw, inputs, selectedContext, testDetail]);

  const clearForm = useCallback(() => {
    analyzeAbortRef.current?.abort();
    if (testDetail) {
      setInputs(buildInitialInputs(testDetail));
      const defaultAdult =
        testDetail.contexts.find(
          (ctx) => ctx.toLowerCase().includes('adulto') && !ctx.toLowerCase().includes('mayor')
        ) ??
        testDetail.contexts[0] ??
        '';
      setSelectedContext(defaultAdult);
    } else {
      setInputs({});
    }
    setAgeYearsRaw('');
    setAgeUnit('years');
    setAgeTouched(false);
    setTouchedFields({});
    setSubmitAttempted(false);
    setAnalysisError(null);
    setAnalysisResult(null);
    setActiveDemoPresetId(null);
    setStatus(testDetail ? 'ready' : 'idle');
  }, [testDetail]);

  const resetWorkspace = useCallback(() => {
    detailAbortRef.current?.abort();
    analyzeAbortRef.current?.abort();
    extractAbortRef.current?.abort();
    setSelectedTestId(null);
    setTestDetail(null);
    setSelectedContext('');
    setAgeYearsRaw('');
    setAgeUnit('years');
    setAgeTouched(false);
    setInputs({});
    setTouchedFields({});
    setSubmitAttempted(false);
    setAnalysisError(null);
    setAnalysisResult(null);
    setActiveDemoPresetId(null);
    setExtractionResult(null);
    setExtractionError(null);
    setExtractedFileName(null);
    setStatus(tests.length > 0 ? 'idle' : 'service_unavailable');
  }, [tests.length]);

  const clearExtraction = useCallback(() => {
    setExtractionResult(null);
    setExtractionError(null);
    setExtractedFileName(null);
  }, []);

  const isLabServiceOperational =
    isReachable &&
    (health?.labRules?.status ?? health?.models.lab.status) === 'operational' &&
    health?.database.status === 'operational';

  const isLabMlDemoOperational =
    isLabServiceOperational && health?.models.lab.status === 'operational';

  const submitAnalysis = useCallback(async () => {
    setSubmitAttempted(true);
    if (!testDetail) {
      return;
    }

    if (!validation.isValid) {
      setAnalysisError('Revise los campos marcados antes de ejecutar el análisis.');
      return;
    }

    if (!isLabServiceOperational) {
      setStatus('service_unavailable');
      setAnalysisError(
        'El servicio de análisis de laboratorio no se encuentra disponible temporalmente.'
      );
      return;
    }

    analyzeAbortRef.current?.abort();
    const controller = new AbortController();
    analyzeAbortRef.current = controller;

    setStatus('processing');
    setAnalysisError(null);
    setAnalysisResult(null);
    setActiveDemoPresetId(null);

    try {
      const payload = {
        lab_test_id: testDetail.id,
        context: selectedContext || null,
        include_experimental_ml_demo: false,
        ...(testDetail.supportsAgeContext && validation.ageValidation.numericValue !== undefined
          ? {
              age_value: validation.ageValidation.numericValue,
              age_unit: ageUnit,
            }
          : {}),
        parameters: testDetail.parameters
          .filter((param) => validation.fieldValidations[param.id]?.numericValue !== undefined)
          .map((param) => ({
            parameter_id: param.id,
            value: validation.fieldValidations[param.id].numericValue as number,
            unit: inputs[param.id]?.unit || param.unit,
          })),
      };

      const response = await analyzeLabResults(payload, controller.signal);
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
        apiErr?.message || 'No fue posible completar el análisis de resultados de laboratorio.'
      );
    }
  }, [ageUnit, inputs, isLabServiceOperational, selectedContext, testDetail, validation]);

  const runDeterministicRulesDemo = useCallback(
    async (preset: LabRulesDemoPreset) => {
      if (!isLabServiceOperational) {
        setAnalysisError('El motor de reglas de laboratorio no está disponible en este momento.');
        return;
      }

      const targetTest = tests.find((item) => item.name.toLowerCase().includes(preset.testKeyword));
      if (!targetTest) {
        setAnalysisError('No se encontró el examen requerido en el catálogo.');
        return;
      }

      detailAbortRef.current?.abort();
      analyzeAbortRef.current?.abort();
      const controller = new AbortController();
      analyzeAbortRef.current = controller;

      setActiveDemoPresetId(preset.id);
      setAnalysisError(null);
      setAnalysisResult(null);
      setStatus('processing');

      try {
        let activeDetail = testDetail;
        if (!activeDetail || activeDetail.id !== targetTest.id) {
          setSelectedTestId(targetTest.id);
          setTestDetailLoading(true);
          activeDetail = await fetchLabTestDetail(targetTest.id, controller.signal);
          setTestDetail(activeDetail);
          setTestDetailLoading(false);
        }

        const matchedContext =
          activeDetail.contexts.find(
            (ctx) => ctx.toLowerCase() === preset.contextMatch.toLowerCase()
          ) ??
          activeDetail.contexts.find((ctx) =>
            ctx.toLowerCase().includes(preset.contextMatch.toLowerCase().split(' ')[0])
          ) ??
          activeDetail.contexts[0] ??
          '';

        const nextInputs: Record<number, LabParameterInputValue> = {};
        const payloadParams: Array<{ parameter_id: number; value: number; unit: string }> = [];

        for (const param of activeDetail.parameters) {
          const lower = param.name.toLowerCase();
          const matchedKey = Object.keys(preset.valuesByKeyword).find((k) => lower.includes(k));
          const numericVal = matchedKey ? preset.valuesByKeyword[matchedKey] : null;
          if (numericVal !== null) {
            nextInputs[param.id] = { rawValue: String(numericVal), unit: param.unit };
            payloadParams.push({
              parameter_id: param.id,
              value: numericVal,
              unit: param.unit,
            });
          } else {
            nextInputs[param.id] = { rawValue: '', unit: param.unit };
          }
        }

        setSelectedContext(matchedContext);
        setInputs(nextInputs);
        setAgeYearsRaw(String(preset.ageValue));
        setAgeUnit(preset.ageUnit);
        setAgeTouched(true);
        setTouchedFields({});
        setSubmitAttempted(false);

        const response = await analyzeLabResults(
          {
            lab_test_id: activeDetail.id,
            context: matchedContext || null,
            age_value: preset.ageValue,
            age_unit: preset.ageUnit,
            include_experimental_ml_demo: false,
            parameters: payloadParams,
          },
          controller.signal
        );
        setAnalysisResult(response);
        setStatus('completed');
      } catch (err) {
        setTestDetailLoading(false);
        const apiErr = err instanceof ApiClientError ? err : null;
        if (apiErr?.isCanceled) return;
        setStatus(
          apiErr && (apiErr.statusCode === 503 || apiErr.isNetworkError)
            ? 'service_unavailable'
            : 'error'
        );
        setAnalysisError(
          apiErr?.message || 'No fue posible ejecutar el ejemplo de reglas deterministas.'
        );
      }
    },
    [isLabServiceOperational, testDetail, tests]
  );

  const runAcademicMlDemo = useCallback(
    async (preset: LabAcademicDemoPreset) => {
      if (!isLabMlDemoOperational) {
        setAnalysisError(
          'La demostración académica de Machine Learning no está disponible en este momento.'
        );
        return;
      }

      const metabolicTest = tests.find((item) => item.name.toLowerCase().includes('metab'));
      if (!metabolicTest) {
        setAnalysisError('No se encontró el Perfil metabólico, renal y lipídico en el catálogo.');
        return;
      }

      detailAbortRef.current?.abort();
      analyzeAbortRef.current?.abort();
      const controller = new AbortController();
      analyzeAbortRef.current = controller;

      setActiveDemoPresetId(preset.id);
      setAnalysisError(null);
      setAnalysisResult(null);
      setStatus('processing');

      try {
        let activeDetail = testDetail;
        if (!activeDetail || activeDetail.id !== metabolicTest.id) {
          setSelectedTestId(metabolicTest.id);
          setTestDetailLoading(true);
          activeDetail = await fetchLabTestDetail(metabolicTest.id, controller.signal);
          setTestDetail(activeDetail);
          setTestDetailLoading(false);
        }

        const isOlder = preset.ageYears >= 60;
        const matchedContext =
          activeDetail.contexts.find((ctx) => {
            const lower = ctx.toLowerCase();
            return (
              lower.includes(preset.contextKeyword) &&
              (isOlder ? lower.includes('adulto mayor') : lower.includes('adulto') && !lower.includes('mayor'))
            );
          }) ??
          activeDetail.contexts.find((ctx) => ctx.toLowerCase().includes(preset.contextKeyword)) ??
          activeDetail.contexts[0] ??
          '';

        const nextInputs: Record<number, LabParameterInputValue> = {};
        const payloadParams: Array<{ parameter_id: number; value: number; unit: string }> = [];

        for (const param of activeDetail.parameters) {
          const lower = param.name.toLowerCase();
          let numericVal: number | null = null;
          if (lower.includes('glucosa')) {
            numericVal = preset.valuesByParameterKeyword.glucosa;
          } else if (lower.includes('colesterol')) {
            numericVal = preset.valuesByParameterKeyword.colesterol;
          } else if (lower.includes('triglic')) {
            numericVal = preset.valuesByParameterKeyword.trigliceridos;
          } else if (lower.includes('creatinina')) {
            numericVal = preset.valuesByParameterKeyword.creatinina;
          }
          if (numericVal !== null) {
            nextInputs[param.id] = { rawValue: String(numericVal), unit: param.unit };
            payloadParams.push({
              parameter_id: param.id,
              value: numericVal,
              unit: param.unit,
            });
          } else {
            nextInputs[param.id] = { rawValue: '', unit: param.unit };
          }
        }

        setSelectedContext(matchedContext);
        setInputs(nextInputs);
        setAgeYearsRaw(String(preset.ageYears));
        setAgeUnit('years');
        setAgeTouched(true);
        setTouchedFields({});
        setSubmitAttempted(false);

        const response = await analyzeLabResults(
          {
            lab_test_id: activeDetail.id,
            context: matchedContext || null,
            age_value: preset.ageYears,
            age_unit: 'years',
            include_experimental_ml_demo: true,
            parameters: payloadParams,
          },
          controller.signal
        );
        setAnalysisResult(response);
        setStatus('completed');
      } catch (err) {
        setTestDetailLoading(false);
        const apiErr = err instanceof ApiClientError ? err : null;
        if (apiErr?.isCanceled) return;
        setStatus(
          apiErr && (apiErr.statusCode === 503 || apiErr.isNetworkError)
            ? 'service_unavailable'
            : 'error'
        );
        setAnalysisError(
          apiErr?.message || 'No fue posible ejecutar la demostración académica de Machine Learning.'
        );
      }
    },
    [isLabMlDemoOperational, testDetail, tests]
  );

  const uploadLabDocument = useCallback(
    async (file: File) => {
      if (!isReachable || tests.length === 0) {
        setExtractionError(
          'El servidor de laboratorio aún no está disponible para procesar documentos.'
        );
        return;
      }

      const maxBytes = 10 * 1024 * 1024;
      if (file.size === 0) {
        setExtractionError('El archivo seleccionado está vacío.');
        return;
      }
      if (file.size > maxBytes) {
        setExtractionError('El archivo supera el límite máximo permitido de 10 MB.');
        return;
      }

      const lowerName = file.name.toLowerCase();
      const lowerMime = (file.type || '').toLowerCase();
      const isImage =
        lowerMime.startsWith('image/') ||
        lowerName.endsWith('.jpg') ||
        lowerName.endsWith('.jpeg') ||
        lowerName.endsWith('.png') ||
        lowerName.endsWith('.webp');
      const isPdfOrText =
        lowerMime === 'application/pdf' ||
        lowerMime === 'text/plain' ||
        lowerMime === 'text/csv' ||
        lowerName.endsWith('.pdf') ||
        lowerName.endsWith('.txt') ||
        lowerName.endsWith('.csv');

      if (!isImage && !isPdfOrText) {
        setExtractionError(
          'Formato no admitido. Cargue un reporte de laboratorio en PDF, imagen (JPG/PNG) o texto (TXT/CSV).'
        );
        return;
      }

      extractAbortRef.current?.abort();
      detailAbortRef.current?.abort();
      analyzeAbortRef.current?.abort();
      const controller = new AbortController();
      extractAbortRef.current = controller;

      setExtractingDocument(true);
      setExtractionError(null);
      setExtractionResult(null);
      setExtractedFileName(file.name);
      setExtractionProgressPercent(isImage ? 5 : null);
      setExtractionProgress(
        isImage
          ? 'Iniciando reconocimiento óptico local (OCR) sobre la imagen...'
          : 'Extrayendo resultados del documento en el servidor...'
      );

      try {
        let extracted: LabDocumentExtractionResponse;
        if (isImage) {
          const ocrText = await extractTextFromLabImage(file, (pct, label) => {
            setExtractionProgressPercent(pct);
            setExtractionProgress(label);
          });
          setExtractionProgressPercent(null);
          setExtractionProgress('Interpretando parámetros clínicos en el servidor...');
          extracted = await extractLabDocument({
            rawText: ocrText,
            labTestId: selectedTestId,
            signal: controller.signal,
          });
        } else {
          extracted = await extractLabDocument({
            file,
            labTestId: selectedTestId,
            signal: controller.signal,
          });
        }

        const targetTestId = extracted.detectedTestId ?? selectedTestId ?? tests[0]?.id ?? null;
        if (!targetTestId) {
          throw new Error('No se pudo asociar el documento con una prueba disponible en el catálogo.');
        }

        let activeDetail = testDetail;
        if (!activeDetail || activeDetail.id !== targetTestId) {
          setSelectedTestId(targetTestId);
          setTestDetailLoading(true);
          activeDetail = await fetchLabTestDetail(targetTestId, controller.signal);
          setTestDetail(activeDetail);
          setTestDetailLoading(false);
        }

        const nextInputs = buildInitialInputs(activeDetail);
        const nextTouched: Record<number, boolean> = {};
        for (const item of extracted.extractedParameters) {
          if (nextInputs[item.parameterId]) {
            nextInputs[item.parameterId] = {
              rawValue: String(item.value),
              unit: item.unit,
            };
            nextTouched[item.parameterId] = true;
          }
        }

        const matchedContext =
          extracted.detectedContext && activeDetail.contexts.includes(extracted.detectedContext)
            ? extracted.detectedContext
            : activeDetail.contexts.find(
                (ctx) => ctx.toLowerCase().includes('adulto') && !ctx.toLowerCase().includes('mayor')
              ) ??
              activeDetail.contexts[0] ??
              '';

        setSelectedContext(matchedContext);
        setInputs(nextInputs);
        setTouchedFields(nextTouched);
        if (extracted.detectedAgeValue !== null) {
          setAgeYearsRaw(String(extracted.detectedAgeValue));
          setAgeUnit(extracted.detectedAgeUnit ?? 'years');
          setAgeTouched(true);
        }
        setSubmitAttempted(false);
        setAnalysisResult(null);
        setAnalysisError(null);
        setActiveDemoPresetId(null);
        setExtractionResult(extracted);
        setStatus('ready');
      } catch (err) {
        setTestDetailLoading(false);
        const apiErr = err instanceof ApiClientError ? err : null;
        if (apiErr?.isCanceled) return;
        setExtractionError(
          apiErr?.message ||
            (err instanceof Error
              ? err.message
              : 'No fue posible extraer los datos del examen cargado.')
        );
      } finally {
        setExtractingDocument(false);
        setExtractionProgress(null);
        setExtractionProgressPercent(null);
      }
    },
    [isReachable, selectedTestId, testDetail, tests]
  );

  const refreshAll = useCallback(() => {
    refreshHealth();
    if (isReachable && isDatabaseOperational) {
      void loadCatalog();
    }
  }, [isDatabaseOperational, isReachable, loadCatalog, refreshHealth]);

  return {
    health,
    healthLoading,
    isReachable,
    isLabServiceOperational,
    isLabMlDemoOperational,
    activeDemoPresetId,
    tests,
    catalogLoading,
    catalogError,
    selectedTestId,
    testDetail,
    testDetailLoading,
    selectedContext,
    setSelectedContext,
    ageYearsRaw,
    ageUnit,
    ageTouched,
    updateAgeYears,
    updateAgeUnit,
    inputs,
    touchedFields,
    submitAttempted,
    validation,
    status,
    analysisResult,
    analysisError,
    selectTest,
    updateParameterValue,
    updateParameterUnit,
    clearForm,
    resetWorkspace,
    submitAnalysis,
    runAcademicMlDemo,
    runDeterministicRulesDemo,
    extractingDocument,
    extractionProgress,
    extractionProgressPercent,
    extractionResult,
    extractionError,
    extractedFileName,
    uploadLabDocument,
    clearExtraction,
    refreshAll,
  };
}
