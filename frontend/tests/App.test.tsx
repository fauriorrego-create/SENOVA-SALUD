import { CssBaseline, ThemeProvider } from '@mui/material';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { AppRoutes } from '../src/app/router';
import { sanovaTheme } from '../src/app/theme';
import * as healthService from '../src/shared/services/healthService';
import { httpClient } from '../src/shared/services/httpClient';

function renderAppAt(initialRoute = '/') {
  return render(
    <ThemeProvider theme={sanovaTheme}>
      <CssBaseline />
      <MemoryRouter initialEntries={[initialRoute]}>
        <AppRoutes />
      </MemoryRouter>
    </ThemeProvider>
  );
}

describe('Sanova platform navigation, design system, and landing page', () => {
  beforeEach(() => {
    vi.spyOn(healthService, 'getSystemHealth').mockResolvedValue({
      service: 'Sanova API',
      version: '0.1.0',
      status: 'degraded',
      api: { status: 'operational', detail: 'Servicio REST de Sanova operativo.' },
      database: {
        status: 'not_configured',
        detail: 'Conexión a PostgreSQL/Supabase aún no configurada.',
      },
      labRules: {
        status: 'unavailable',
        detail: 'Motor de reglas de laboratorio pendiente de conexión a BD.',
      },
      models: {
        xray: {
          status: 'unavailable',
          detail: 'El modelo de análisis radiográfico aún no se encuentra disponible.',
        },
        lab: {
          status: 'unavailable',
          detail: 'El servicio de análisis de laboratorio aún no se encuentra disponible.',
        },
      },
      timestamp: '2026-11-26T15:00:00Z',
    });
  });

  it('renders the redesigned Sanova landing page with differentiated availability status and no internal task IDs', async () => {
    const user = userEvent.setup();
    const { container } = renderAppAt('/');

    const statusChip = await screen.findByText(/Parcialmente disponible/i);
    expect(statusChip).toBeInTheDocument();

    expect(
      screen.getByRole('heading', {
        name: /Inteligencia artificial al servicio de la salud\./i,
      })
    ).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /Cómo funciona Sanova/i })).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: /Fundamentos científicos y tecnológicos/i })
    ).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: /Diseñada con responsabilidad desde la arquitectura/i })
    ).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: /Explore los módulos de análisis de Sanova/i })
    ).toBeInTheDocument();
    expect(
      screen.getByText(/Aviso de responsabilidad médica y privacidad/i)
    ).toBeInTheDocument();

    // Ensure no internal task codes or internal architecture labels leak to end users
    expect(container.textContent).not.toMatch(/\bT0[1-9]\b|\bT[1-3]\d\b|Feature Architecture/i);

    // Open differentiated subsystem popover and verify all 5 individual status rows
    await user.click(statusChip);
    expect(await screen.findByText(/Disponibilidad de componentes/i)).toBeInTheDocument();
    expect(screen.getByText(/^API REST$/i)).toBeInTheDocument();
    expect(screen.getByText(/^Base de datos$/i)).toBeInTheDocument();
    expect(screen.getByText(/^Reglas de laboratorio$/i)).toBeInTheDocument();
    expect(screen.getByText(/^Modelo ML laboratorio$/i)).toBeInTheDocument();
    expect(screen.getByText(/^Modelo DL radiografías$/i)).toBeInTheDocument();
  });

  it('navigates between Home, X-ray analysis, and Laboratory analysis with active route state', async () => {
    const user = userEvent.setup();
    renderAppAt('/');

    await user.click(screen.getByRole('link', { name: /Analizar radiografía/i }));
    expect(
      screen.getByRole('heading', { name: /Análisis de radiografías \(rayos X\)/i })
    ).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /^Radiografías$/i })).toHaveAttribute(
      'aria-current',
      'page'
    );

    await user.click(screen.getByRole('link', { name: /^Laboratorio$/i }));
    expect(
      screen.getByRole('heading', { name: /Análisis de resultados de laboratorio/i })
    ).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /^Laboratorio$/i })).toHaveAttribute(
      'aria-current',
      'page'
    );
  });

  it('opens mobile navigation drawer via menu button', async () => {
    const user = userEvent.setup();
    renderAppAt('/');

    await user.click(screen.getByRole('button', { name: /Abrir menú de navegación/i }));
    expect(screen.getByRole('navigation', { name: /Menú móvil/i })).toBeInTheDocument();
  });

  it('configures the Axios HTTP client for versioned REST API calls', () => {
    expect(httpClient.defaults.baseURL).toMatch(/\/api\/v1$/);
  });
});
