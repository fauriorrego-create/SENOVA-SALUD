import { CssBaseline, ThemeProvider } from '@mui/material';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { sanovaTheme } from '../src/app/theme';
import {
  LabAnalysisPage,
  validateLabParameterInput,
} from '../src/features/lab-analysis';
import { validateAgeYearsInput } from '../src/features/lab-analysis/validation/labValidation';
import { LabDynamicForm } from '../src/features/lab-analysis/components/LabDynamicForm';
import { LabResultsPanel } from '../src/features/lab-analysis/components/LabResultsPanel';
import * as labService from '../src/features/lab-analysis/services/labService';
import type {
  LabAnalysisResponse,
  LabParameterDefinition,
  LabTestDetail,
} from '../src/features/lab-analysis/types/lab.types';
import * as healthService from '../src/shared/services/healthService';

// Synthetic unit-test fixtures (strictly for automated component/validation testing, never clinical data)
const SYNTHETIC_PARAMETER_FIXTURE: LabParameterDefinition = {
  id: 101,
  name: 'Parámetro de prueba sintético',
  unit: 'mg/dL',
  allowedUnits: ['mg/dL'],
  required: true,
  allowNegative: false,
  referenceRanges: [
    {
      id: 1,
      minValue: 70,
      maxValue: 100,
      context: 'Contexto de prueba',
      source: 'Fixture técnico de prueba unitaria',
      version: 'test-v1',
    },
  ],
};

const SYNTHETIC_TEST_DETAIL: LabTestDetail = {
  id: 1,
  name: 'Prueba sintética de contrato',
  description: 'Fixture exclusivamente técnico para pruebas de formulario dinámico.',
  status: 'active',
  contexts: ['Contexto de prueba'],
  parameters: [SYNTHETIC_PARAMETER_FIXTURE],
};

describe('Laboratory analysis workspace, validations, and dynamic contract components', () => {
  beforeEach(() => {
    vi.spyOn(healthService, 'getSystemHealth').mockResolvedValue({
      service: 'Sanova API',
      version: '0.1.0',
      status: 'degraded',
      api: { status: 'operational', detail: 'API operativa.' },
      database: { status: 'not_configured', detail: 'BD no configurada.' },
      models: {
        xray: { status: 'unavailable', detail: 'No disponible.' },
        lab: { status: 'unavailable', detail: 'No disponible.' },
      },
      timestamp: '2026-11-26T15:00:00Z',
    });

    vi.spyOn(labService, 'fetchLabTests').mockRejectedValue(
      new Error('Catálogo aún no disponible')
    );
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('shows honest unavailable state on LabAnalysisPage without inventing parameters', async () => {
    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <MemoryRouter initialEntries={['/lab-analysis']}>
          <LabAnalysisPage />
        </MemoryRouter>
      </ThemeProvider>
    );

    expect(
      await screen.findByText(/Catálogo de pruebas de laboratorio pendiente de habilitación/i)
    ).toBeInTheDocument();
  });

  it('validates numeric format, rejects incompatible units, and allows abnormal admissible values (RN-010)', () => {
    const emptyCheck = validateLabParameterInput(
      SYNTHETIC_PARAMETER_FIXTURE,
      { rawValue: '', unit: 'mg/dL' },
      'Contexto de prueba'
    );
    expect(emptyCheck.error).toMatch(/Ingrese el valor/i);

    const alphaCheck = validateLabParameterInput(
      SYNTHETIC_PARAMETER_FIXTURE,
      { rawValue: 'abc', unit: 'mg/dL' },
      'Contexto de prueba'
    );
    expect(alphaCheck.error).toMatch(/valor numérico válido/i);

    const wrongUnitCheck = validateLabParameterInput(
      SYNTHETIC_PARAMETER_FIXTURE,
      { rawValue: '85', unit: 'g/L' },
      'Contexto de prueba'
    );
    expect(wrongUnitCheck.error).toMatch(/Unidad incompatible/i);

    // RN-010: out-of-range value must NOT be rejected; only advisory shown
    const highValueCheck = validateLabParameterInput(
      SYNTHETIC_PARAMETER_FIXTURE,
      { rawValue: '165.5', unit: 'mg/dL' },
      'Contexto de prueba'
    );
    expect(highValueCheck.error).toBeUndefined();
    expect(highValueCheck.numericValue).toBe(165.5);
    expect(highValueCheck.advisory).toMatch(/Por encima del intervalo de referencia/i);

    // Exact inclusive bounds (70 and 100) must NOT show out-of-range advisory
    expect(
      validateLabParameterInput(
        SYNTHETIC_PARAMETER_FIXTURE,
        { rawValue: '70', unit: 'mg/dL' },
        'Contexto de prueba'
      ).advisory
    ).toBeUndefined();
    expect(
      validateLabParameterInput(
        SYNTHETIC_PARAMETER_FIXTURE,
        { rawValue: '100', unit: 'mg/dL' },
        'Contexto de prueba'
      ).advisory
    ).toBeUndefined();

    // Exact exclusive clinical decision limit (minValue: null, < 200) flags 200 but not 199.9
    const upperLimitParam: LabParameterDefinition = {
      ...SYNTHETIC_PARAMETER_FIXTURE,
      id: 102,
      name: 'Límite superior sintético',
      referenceRanges: [
        {
          id: 2,
          minValue: null,
          maxValue: 200,
          context: 'Contexto de prueba',
          source: 'NCEP ATP III fixture',
          version: 'test-v1',
        },
      ],
    };
    expect(
      validateLabParameterInput(upperLimitParam, { rawValue: '199.9', unit: 'mg/dL' }, 'Contexto de prueba').advisory
    ).toBeUndefined();
    expect(
      validateLabParameterInput(upperLimitParam, { rawValue: '200', unit: 'mg/dL' }, 'Contexto de prueba').advisory
    ).toMatch(/Igual o superior al límite orientativo/i);
  });

  it('renders LabDynamicForm actions and LabResultsPanel visualization cleanly', async () => {
    const user = userEvent.setup();
    const onChangeValue = vi.fn();
    const onClearForm = vi.fn();
    const onSubmit = vi.fn();

    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <LabDynamicForm
          testDetail={SYNTHETIC_TEST_DETAIL}
          selectedContext="Contexto de prueba"
          onSelectContext={vi.fn()}
          inputs={{ 101: { rawValue: '92', unit: 'mg/dL' } }}
          touchedFields={{ 101: true }}
          submitAttempted={false}
          contextError={null}
          fieldValidations={{ 101: { numericValue: 92 } }}
          isFormValid={true}
          isServiceAvailable={true}
          isSubmitting={false}
          onChangeValue={onChangeValue}
          onChangeUnit={vi.fn()}
          onSubmit={onSubmit}
          onClearForm={onClearForm}
          onNewAnalysis={vi.fn()}
        />
      </ThemeProvider>
    );

    await user.click(screen.getByRole('button', { name: /Limpiar formulario/i }));
    expect(onClearForm).toHaveBeenCalledTimes(1);

    await user.click(screen.getByRole('button', { name: /Analizar resultados/i }));
    expect(onSubmit).toHaveBeenCalledTimes(1);

    const syntheticResult: LabAnalysisResponse = {
      testName: 'Prueba sintética de contrato',
      context: 'Contexto de prueba',
      summary: 'Resumen de prueba técnica.',
      parameters: [
        {
          parameterId: 101,
          parameterName: 'Parámetro de prueba sintético',
          enteredValue: 92,
          unit: 'mg/dL',
          referenceMin: 70,
          referenceMax: 100,
          referenceContext: 'Contexto de prueba',
          referenceSource: 'Fixture técnico',
          classification: 'normal',
          observation: 'Valor dentro del intervalo de referencia.',
        },
      ],
      observations: ['Observación técnica de contrato.'],
      limitations: ['Solo para verificación de componente.'],
      methodVersion: 'rules-test-v1',
      disclaimer: 'Resultado orientativo.',
      analyzedAt: '2026-11-26T15:00:00Z',
    };

    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <LabResultsPanel status="completed" result={syntheticResult} error={null} />
      </ThemeProvider>
    );

    expect(screen.getByText(/Interpretación orientativa — Prueba sintética de contrato/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Dentro del intervalo/i).length).toBeGreaterThan(0);

    // Separated experimental ML panel renders distinct disclaimers and zero arbitrary clinical bands
    const withExperimentalMl: LabAnalysisResponse = {
      ...syntheticResult,
      mlAssessment: {
        status: 'experimental_completed',
        modelName: 'sanova_lab_hba1c_pattern_nhanes',
        modelVersion: '1.0.0',
        probability: 0.342,
        calibrated: true,
        threshold: null,
        patternLabel: 'Estimación experimental de asociación con HbA1c elevada (≥ 5.7 %)',
        summary: 'Estimación complementaria independiente de las reglas deterministas.',
        limitations: ['Entrenado en CDC NHANES (EE. UU.); no validado en Colombia.'],
        disclaimer: 'No constituye diagnóstico de diabetes ni riesgo futuro.',
      },
    };
    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <LabResultsPanel status="completed" result={withExperimentalMl} error={null} />
      </ThemeProvider>
    );
    expect(screen.getByText(/Estimación experimental por Machine Learning/i)).toBeInTheDocument();
    expect(screen.getByText(/34\.2%/i)).toBeInTheDocument();
    expect(screen.getByText(/No constituye diagnóstico de diabetes ni riesgo futuro/i)).toBeInTheDocument();
  });

  it('validates temporary adult integer Age (años) and shows NHANES >80 censoring advisory without blocking', () => {
    expect(validateAgeYearsInput('').error).toBeUndefined();
    expect(validateAgeYearsInput('17').error).toMatch(/18 a 110 años/i);
    expect(validateAgeYearsInput('45.5').error).toMatch(/edad entera/i);
    expect(validateAgeYearsInput('115').error).toMatch(/18 a 110 años/i);

    const validAdult = validateAgeYearsInput('52');
    expect(validAdult.error).toBeUndefined();
    expect(validAdult.numericValue).toBe(52);
    expect(validAdult.advisory).toBeUndefined();

    const overTopCode = validateAgeYearsInput('86');
    expect(overTopCode.error).toBeUndefined();
    expect(overTopCode.numericValue).toBe(86);
    expect(overTopCode.advisory).toMatch(/80 años/i);

    // Renders Edad (años) field ONLY when supportsAgeContext is true (metabolic profile, not CBC)
    const { rerender } = render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <LabDynamicForm
          testDetail={{ ...SYNTHETIC_TEST_DETAIL, supportsAgeContext: false }}
          selectedContext="Contexto de prueba"
          onSelectContext={vi.fn()}
          inputs={{ 101: { rawValue: '92', unit: 'mg/dL' } }}
          touchedFields={{}}
          submitAttempted={false}
          contextError={null}
          fieldValidations={{ 101: { numericValue: 92 } }}
          isFormValid={true}
          isServiceAvailable={true}
          isSubmitting={false}
          onChangeValue={vi.fn()}
          onChangeUnit={vi.fn()}
          onSubmit={vi.fn()}
          onClearForm={vi.fn()}
          onNewAnalysis={vi.fn()}
        />
      </ThemeProvider>
    );
    expect(screen.queryByLabelText(/Edad \(años\)/i)).not.toBeInTheDocument();

    rerender(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <LabDynamicForm
          testDetail={{ ...SYNTHETIC_TEST_DETAIL, supportsAgeContext: true }}
          selectedContext="Contexto de prueba"
          onSelectContext={vi.fn()}
          ageYearsRaw="48"
          ageTouched={true}
          ageValidation={{ numericValue: 48 }}
          onChangeAgeYears={vi.fn()}
          inputs={{ 101: { rawValue: '92', unit: 'mg/dL' } }}
          touchedFields={{}}
          submitAttempted={false}
          contextError={null}
          fieldValidations={{ 101: { numericValue: 92 } }}
          isFormValid={true}
          isServiceAvailable={true}
          isSubmitting={false}
          onChangeValue={vi.fn()}
          onChangeUnit={vi.fn()}
          onSubmit={vi.fn()}
          onClearForm={vi.fn()}
          onNewAnalysis={vi.fn()}
        />
      </ThemeProvider>
    );
    expect(screen.getByLabelText(/Edad \(años\)/i)).toBeInTheDocument();
  });

  it('renders controlled academic ML demo presets and invokes callback with synthetic presets', async () => {
    const { LabAcademicMlDemoPanel, LAB_ACADEMIC_ML_DEMO_PRESETS } = await import(
      '../src/features/lab-analysis/components/LabAcademicMlDemoPanel'
    );
    const user = userEvent.setup();
    const onRunPreset = vi.fn();

    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <LabAcademicMlDemoPanel
          isMlDemoAvailable={true}
          isBusy={false}
          activePresetId={null}
          onRunPreset={onRunPreset}
        />
      </ThemeProvider>
    );

    expect(
      screen.getByText(/Demostración académica controlada de Machine Learning/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/estatinas/i)).toBeInTheDocument();
    expect(screen.getByText(/población colombiana/i)).toBeInTheDocument();

    const buttons = screen.getAllByRole('button', { name: /Ejecutar demo/i });
    expect(buttons).toHaveLength(LAB_ACADEMIC_ML_DEMO_PRESETS.length);
    await user.click(buttons[1]);
    expect(onRunPreset).toHaveBeenCalledWith(LAB_ACADEMIC_ML_DEMO_PRESETS[1]);
  });

  it('classifies all 5 population groups across days, months, and years and supports rules demo tab', async () => {
    const { classifyPopulationFromAge } = await import('../src/shared/utils/populationGroup');
    const { LabAcademicMlDemoPanel, LAB_RULES_POPULATION_DEMO_PRESETS } = await import(
      '../src/features/lab-analysis/components/LabAcademicMlDemoPanel'
    );

    const newborn = classifyPopulationFromAge('10', 'days');
    expect(newborn.error).toBeUndefined();
    expect(newborn.profile?.group).toBe('newborn');
    expect(newborn.profile?.supportsNhanesMl).toBe(false);
    expect(newborn.profile?.supportsXrayAi).toBe(false);

    const infant = classifyPopulationFromAge('6', 'months');
    expect(infant.profile?.group).toBe('child');
    expect(infant.profile?.isInfantUnder1Year).toBe(true);

    const child = classifyPopulationFromAge('8', 'years');
    expect(child.profile?.group).toBe('child');
    expect(child.profile?.isInfantUnder1Year).toBe(false);

    const adolescent = classifyPopulationFromAge('15', 'years');
    expect(adolescent.profile?.group).toBe('adolescent');
    expect(adolescent.profile?.supportsNhanesMl).toBe(false);
    expect(adolescent.profile?.supportsXrayAi).toBe(false);

    const adult = classifyPopulationFromAge('35', 'years');
    expect(adult.profile?.group).toBe('adult');
    expect(adult.profile?.supportsNhanesMl).toBe(true);
    expect(adult.profile?.supportsXrayAi).toBe(true);

    const older = classifyPopulationFromAge('72', 'years');
    expect(older.profile?.group).toBe('older_adult');
    expect(older.profile?.supportsNhanesMl).toBe(true);
    expect(older.profile?.supportsXrayAi).toBe(true);

    const user = userEvent.setup();
    const onRunRulesPreset = vi.fn();
    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <LabAcademicMlDemoPanel
          isMlDemoAvailable={true}
          isBusy={false}
          activePresetId={null}
          onRunPreset={vi.fn()}
          onRunRulesPreset={onRunRulesPreset}
        />
      </ThemeProvider>
    );

    await user.click(screen.getByRole('tab', { name: /Ejemplos de reglas por grupo etario/i }));
    const rulesButtons = screen.getAllByRole('button', { name: /Probar reglas/i });
    expect(rulesButtons).toHaveLength(LAB_RULES_POPULATION_DEMO_PRESETS.length);
    await user.click(rulesButtons[0]);
    expect(onRunRulesPreset).toHaveBeenCalledWith(LAB_RULES_POPULATION_DEMO_PRESETS[0]);
  });

  it('renders LabDocumentUploadCard, accepts sample report upload, and displays auto-filled summary chips', async () => {
    const { LabDocumentUploadCard } = await import(
      '../src/features/lab-analysis/components/LabDocumentUploadCard'
    );
    const user = userEvent.setup();
    const onUploadFile = vi.fn();

    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <LabDocumentUploadCard
          isExtracting={false}
          progressLabel={null}
          progressPercent={null}
          extractedFileName="hemograma.pdf"
          extractionError={null}
          extractionResult={{
            detectedTestId: 1,
            detectedTestName: 'Hemograma básico',
            detectedContext: 'Adulto femenino',
            detectedAgeValue: 34,
            detectedAgeUnit: 'years',
            detectedSex: 'female',
            detectedFasting: false,
            extractedParameters: [
              {
                parameterId: 1,
                parameterName: 'Hemoglobina',
                value: 13.8,
                unit: 'g/dL',
                rawValue: '13.8',
                convertedUnit: false,
              },
              {
                parameterId: 4,
                parameterName: 'Plaquetas',
                value: 265,
                unit: '×10³/µL',
                rawValue: '265.000',
                rawUnit: '/mm3',
                convertedUnit: true,
                conversionNote: 'Convertido automáticamente de 265.000 /mm³ a 265 ×10³/µL.',
              },
            ],
            missingRequiredParameters: [],
            warnings: [],
            sourceType: 'pdf',
          }}
          onUploadFile={onUploadFile}
          onClearExtraction={vi.fn()}
        />
      </ThemeProvider>
    );

    expect(screen.getByText(/Subir examen para autocompletar/i)).toBeInTheDocument();
    expect(screen.getByText(/Formulario autocompletado \(2 parámetros\)/i)).toBeInTheDocument();
    expect(screen.getByText(/Hemoglobina: 13\.8 g\/dL/i)).toBeInTheDocument();
    expect(screen.getByText(/Plaquetas: 265 ×10³\/µL ↻/i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /Ejemplo Hemograma/i }));
    expect(onUploadFile).toHaveBeenCalledTimes(1);
    expect(onUploadFile.mock.calls[0][0].name).toBe('ejemplo_hemograma.txt');
  });
});
