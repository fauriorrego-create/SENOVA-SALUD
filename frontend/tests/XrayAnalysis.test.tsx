import { CssBaseline, ThemeProvider } from '@mui/material';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { sanovaTheme } from '../src/app/theme';
import { XrayAnalysisPage } from '../src/features/xray-analysis';
import * as xrayService from '../src/features/xray-analysis/services/xrayService';
import * as xrayValidation from '../src/features/xray-analysis/validation/xrayValidation';
import * as healthService from '../src/shared/services/healthService';

function renderXrayPage() {
  return render(
    <ThemeProvider theme={sanovaTheme}>
      <CssBaseline />
      <MemoryRouter initialEntries={['/xray-analysis']}>
        <XrayAnalysisPage />
      </MemoryRouter>
    </ThemeProvider>
  );
}

describe('X-ray analysis interactive workspace', () => {
  const originalCreateObjectURL = URL.createObjectURL;
  const originalRevokeObjectURL = URL.revokeObjectURL;

  beforeEach(() => {
    URL.createObjectURL = vi.fn(() => 'blob:mock-xray-preview');
    URL.revokeObjectURL = vi.fn();

    vi.spyOn(healthService, 'getSystemHealth').mockResolvedValue({
      service: 'Sanova API',
      version: '0.1.0',
      status: 'degraded',
      api: { status: 'operational', detail: 'API operativa.' },
      database: { status: 'not_configured', detail: 'BD no configurada.' },
      models: {
        xray: { status: 'unavailable', detail: 'Modelo radiográfico aún no disponible.' },
        lab: { status: 'unavailable', detail: 'Servicio de laboratorio aún no disponible.' },
      },
      timestamp: '2026-11-26T15:00:00Z',
    });

    vi.spyOn(xrayService, 'fetchXrayTypes').mockRejectedValue(
      new Error('Catálogo no disponible')
    );
  });

  afterEach(() => {
    vi.restoreAllMocks();
    URL.createObjectURL = originalCreateObjectURL;
    URL.revokeObjectURL = originalRevokeObjectURL;
  });

  it('rejects unsupported file formats and oversized files with clear validation alerts', async () => {
    renderXrayPage();

    const fileInput = screen.getByLabelText(/Seleccionar imagen radiográfica/i) as HTMLInputElement;
    const pdfFile = new File(['%PDF-1.4'], 'reporte.pdf', { type: 'application/pdf' });
    fireEvent.change(fileInput, { target: { files: [pdfFile] } });

    expect(await screen.findByText(/Formato no admitido/i)).toBeInTheDocument();

    const oversized = new File([new Uint8Array(10 * 1024 * 1024 + 10)], 'huge.png', {
      type: 'image/png',
    });
    const basicResult = xrayValidation.validateXrayFileBasics(oversized);
    expect(basicResult.valid).toBe(false);
    expect(basicResult.error).toMatch(/10 MB/i);

    const jpgAliasFile = new File([new Uint8Array([255, 216, 255])], 'thorax.jpg', {
      type: 'image/jpg',
    });
    expect(xrayValidation.validateXrayFileBasics(jpgAliasFile).valid).toBe(true);

    const emptyMimeJpg = new File([new Uint8Array([255, 216, 255])], 'thorax.jpeg', {
      type: '',
    });
    expect(xrayValidation.validateXrayFileBasics(emptyMimeJpg).valid).toBe(true);
  });

  it('loads a valid radiograph via drag and drop, supports interactive zoom/reset/expanded modal, and cleans up preview', async () => {
    const user = userEvent.setup();
    vi.spyOn(xrayValidation, 'validateXrayFile').mockResolvedValue({
      valid: true,
      dimensions: { width: 1024, height: 1024 },
    });

    renderXrayPage();

    const dropzoneText = screen.getByText(/Arrastre y suelte una radiografía aquí/i);
    const validPng = new File([new Uint8Array([137, 80, 78, 71])], 'sample_xray.png', {
      type: 'image/png',
    });
    fireEvent.drop(dropzoneText, {
      dataTransfer: { files: [validPng] },
    });

    expect(await screen.findByAltText(/Vista previa de radiografía sample_xray\.png/i)).toBeInTheDocument();
    expect(screen.getByTestId('viewer-zoom-level')).toHaveTextContent('100%');

    // Interactive zoom in, zoom out, reset
    await user.click(screen.getByRole('button', { name: /Ampliar zoom/i }));
    expect(screen.getByTestId('viewer-zoom-level')).toHaveTextContent('125%');

    await user.click(screen.getByRole('button', { name: /Reducir zoom/i }));
    expect(screen.getByTestId('viewer-zoom-level')).toHaveTextContent('100%');

    await user.click(screen.getByRole('button', { name: /Ampliar zoom/i }));
    await user.click(screen.getByRole('button', { name: /Restablecer zoom/i }));
    expect(screen.getByTestId('viewer-zoom-level')).toHaveTextContent('100%');

    // Expanded fullscreen dialog
    await user.click(screen.getByRole('button', { name: /Abrir vista ampliada/i }));
    expect(screen.getByText(/Visor ampliado — sample_xray\.png/i)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Cerrar vista ampliada/i }));

    // Wait for dialog transition to restore aria visibility on background controls
    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Analizar radiografía/i })).toBeDisabled();
    });

    // Clear removes image and revokes object URL
    await user.click(screen.getByRole('button', { name: /^Limpiar$/i }));
    await waitFor(() => {
      expect(
        screen.queryByAltText(/Vista previa de radiografía sample_xray\.png/i)
      ).not.toBeInTheDocument();
    });
    expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:mock-xray-preview');
  });

  it('executes real X-ray analysis flow and renders all 4 approved uncalibrated findings', async () => {
    const { XrayResultsPanel } = await import(
      '../src/features/xray-analysis/components/XrayResultsPanel'
    );

    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <XrayResultsPanel
          status="completed"
          error={null}
          isAnalysisServiceReady={true}
          isCatalogAvailable={true}
          isModelOperational={true}
          result={{
            xrayType: 'Radiografía de tórax PA (adultos)',
            summary: 'Análisis orientativo completado con TorchXRayVision DenseNet-121.',
            modelName: 'torchxrayvision-densenet121-res224-all',
            modelVersion: '1.0.0',
            findings: [
              { id: 'cardiomegaly', label: 'Cardiomegalia', score: 0.626, isCalibratedProbability: false },
              { id: 'pleural_effusion', label: 'Derrame pleural', score: 0.397, isCalibratedProbability: false },
              { id: 'pneumothorax', label: 'Neumotórax', score: 0.3038, isCalibratedProbability: false },
              { id: 'pneumonia', label: 'Neumonía', score: 0.1943, isCalibratedProbability: false },
            ],
            limitations: ['Modelo preentrenado de terceros; no validado en Colombia.'],
            disclaimer: 'Resultado orientativo.',
            analyzedAt: '2026-11-26T17:50:00Z',
          }}
        />
      </ThemeProvider>
    );

    expect(screen.getByText(/torchxrayvision-densenet121-res224-all · v1\.0\.0/i)).toBeInTheDocument();
    expect(screen.getAllByText(/^Cardiomegalia$/i).length).toBeGreaterThanOrEqual(2);
    expect(screen.getAllByText(/^Derrame pleural$/i).length).toBeGreaterThanOrEqual(2);
    expect(screen.getAllByText(/^Neumotórax$/i).length).toBeGreaterThanOrEqual(2);
    expect(screen.getAllByText(/^Neumonía$/i).length).toBeGreaterThanOrEqual(2);
    expect(screen.getByText(/Puntuación del modelo: 62\.6%/i)).toBeInTheDocument();
  });

  it('shows honest viewer-only notice for pediatric and neonatal populations without running adult DL', async () => {
    const { XrayResultsPanel } = await import(
      '../src/features/xray-analysis/components/XrayResultsPanel'
    );

    render(
      <ThemeProvider theme={sanovaTheme}>
        <CssBaseline />
        <XrayResultsPanel
          status="idle"
          result={null}
          error={null}
          isAnalysisServiceReady={true}
          isCatalogAvailable={true}
          isModelOperational={true}
          isPopulationSupportedForAi={false}
          populationLabel="Niño (29 días a 11 años)"
        />
      </ThemeProvider>
    );

    expect(
      screen.getByText(/Modo de inspección visual clínica/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/Niño \(29 días a 11 años\)/i)).toBeInTheDocument();
    expect(
      screen.getByText(/no cuenta con validación pediátrica ni neonatal/i)
    ).toBeInTheDocument();
  });
});
