import {
  classifyPopulationFromAge,
  type AgeUnit,
  type PopulationProfile,
} from '../../../shared/utils/populationGroup';
import type {
  LabFieldValidation,
  LabParameterDefinition,
  LabParameterInputValue,
  LabReferenceRange,
  LabTestDetail,
} from '../types/lab.types';

const NUMERIC_PATTERN = /^[+-]?(\d+([.,]\d+)?|[.,]\d+)$/;
const INTEGER_PATTERN = /^\d+$/;

export function validateAgeYearsInput(
  rawAge: string,
  options: {
    required?: boolean;
    minAge?: number;
    maxAge?: number;
    mlMaxUncensored?: number;
  } = {}
): LabFieldValidation {
  const { required = false, minAge = 18, maxAge = 110, mlMaxUncensored = 80 } = options;
  const trimmed = rawAge.trim();

  if (!trimmed) {
    if (required) {
      return { error: 'Ingrese la edad en años enteros para la evaluación requerida.' };
    }
    return {};
  }

  if (!INTEGER_PATTERN.test(trimmed)) {
    return { error: 'Ingrese únicamente una edad entera en años (sin decimales ni signos).' };
  }

  const parsed = Number.parseInt(trimmed, 10);
  if (!Number.isSafeInteger(parsed) || parsed < minAge || parsed > maxAge) {
    return {
      error: `La edad debe estar dentro del alcance adulto admitido (${minAge} a ${maxAge} años).`,
    };
  }

  const advisory =
    parsed > mlMaxUncensored
      ? `Válida para reglas deterministas. Nota: CDC NHANES agrupa edades ≥ ${mlMaxUncensored} años; el modelo ML no extrapolará por encima de ${mlMaxUncensored} años.`
      : undefined;

  return {
    numericValue: parsed,
    advisory,
  };
}

export function getApplicableReferenceRange(
  parameter: LabParameterDefinition,
  selectedContext: string
): LabReferenceRange | null {
  if (!parameter.referenceRanges.length) {
    return null;
  }
  const normalized = selectedContext.trim().toLowerCase();
  if (normalized) {
    const exact = parameter.referenceRanges.find(
      (range) => range.context.trim().toLowerCase() === normalized
    );
    return exact ?? null;
  }
  return parameter.referenceRanges.length === 1 ? parameter.referenceRanges[0] : null;
}

export function validateLabParameterInput(
  parameter: LabParameterDefinition,
  input: LabParameterInputValue | undefined,
  selectedContext: string
): LabFieldValidation {
  const raw = (input?.rawValue ?? '').trim();
  const unit = (input?.unit ?? parameter.unit).trim();
  const isRequired = parameter.required ?? true;

  if (!raw) {
    if (isRequired) {
      return { error: `Ingrese el valor de ${parameter.name}.` };
    }
    return {};
  }

  if (!NUMERIC_PATTERN.test(raw)) {
    return {
      error: 'Ingrese únicamente un valor numérico válido (use punto o coma decimal).',
    };
  }

  const normalized = Number(raw.replace(',', '.'));
  if (!Number.isFinite(normalized)) {
    return { error: 'El valor numérico ingresado no es válido.' };
  }

  if (!parameter.allowNegative && normalized < 0) {
    return { error: 'Este parámetro no admite valores negativos.' };
  }

  const allowedUnits =
    parameter.allowedUnits && parameter.allowedUnits.length > 0
      ? parameter.allowedUnits
      : [parameter.unit];

  if (!allowedUnits.includes(unit)) {
    return {
      error: `Unidad incompatible para ${parameter.name}. Unidades admitidas: ${allowedUnits.join(', ')}.`,
    };
  }

  const activeRange = getApplicableReferenceRange(parameter, selectedContext);
  let advisory: string | undefined;
  if (activeRange) {
    if (activeRange.minValue === null) {
      if (normalized >= activeRange.maxValue) {
        advisory = `Igual o superior al límite orientativo (< ${activeRange.maxValue} ${parameter.unit}). Se incluirá en el análisis.`;
      }
    } else if (normalized < activeRange.minValue) {
      advisory = `Por debajo del intervalo de referencia (${activeRange.minValue} – ${activeRange.maxValue} ${parameter.unit}). Se incluirá en el análisis.`;
    } else if (normalized > activeRange.maxValue) {
      advisory = `Por encima del intervalo de referencia (${activeRange.minValue} – ${activeRange.maxValue} ${parameter.unit}). Se incluirá en el análisis.`;
    }
  } else if (selectedContext) {
    advisory = 'Sin rango verificado disponible para este parámetro en el grupo seleccionado.';
  }

  return {
    numericValue: normalized,
    advisory,
  };
}

export function validateLabForm(
  testDetail: LabTestDetail,
  values: Record<number, LabParameterInputValue>,
  selectedContext: string,
  rawAgeValue = '',
  requireAge = false,
  ageUnit: AgeUnit = 'years'
): {
  isValid: boolean;
  contextError: string | null;
  ageValidation: LabFieldValidation & { profile?: PopulationProfile };
  fieldValidations: Record<number, LabFieldValidation>;
} {
  const contextError =
    testDetail.contexts.length > 0 && !selectedContext
      ? 'Seleccione el contexto de referencia aplicable.'
      : null;

  let ageValidation: LabFieldValidation & { profile?: PopulationProfile } = {};
  if (testDetail.supportsAgeContext) {
    if (rawAgeValue.trim()) {
      ageValidation = classifyPopulationFromAge(rawAgeValue, ageUnit);
    } else if (requireAge) {
      ageValidation = { error: 'Ingrese una edad válida.' };
    }
  }

  const fieldValidations: Record<number, LabFieldValidation> = {};
  let hasFieldError = false;

  for (const parameter of testDetail.parameters) {
    const result = validateLabParameterInput(parameter, values[parameter.id], selectedContext);
    fieldValidations[parameter.id] = result;
    if (result.error) {
      hasFieldError = true;
    }
  }

  return {
    isValid:
      !contextError &&
      !ageValidation.error &&
      !hasFieldError &&
      testDetail.parameters.length > 0,
    contextError,
    ageValidation,
    fieldValidations,
  };
}
