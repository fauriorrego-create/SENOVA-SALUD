import { CssBaseline, ThemeProvider } from '@mui/material';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { AppRoutes } from '../src/app/router';
import { sanovaTheme } from '../src/app/theme';
import { normalizeApiBaseUrl } from '../src/shared/config/env';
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

  it('renders the redesigned Sanova landing page cleanly without navbar status badge while running internal health checks', async () => {
    const { container } = renderAppAt('/');

    // Internal availability check continues running silently without rendering a navbar status chip
    await waitFor(() => {
      expect(healthService.getSystemHealth).toHaveBeenCalled();
    });
    expect(
      screen.queryByText(/Sistema operativo|Parcialmente disponible|Sistema no disponible/i)
    ).not.toBeInTheDocument();
    expect(screen.queryByText(/Disponibilidad de componentes/i)).not.toBeInTheDocument();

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

  it('configures the Axios HTTP client for versioned REST API calls and normalizes deployment URLs', () => {
    expect(httpClient.defaults.baseURL).toMatch(/\/api\/v1$/);
    expect(normalizeApiBaseUrl('https://sanova-api.onrender.com/')).toBe(
      'https://sanova-api.onrender.com'
    );
    expect(normalizeApiBaseUrl(' "https://sanova-api.onrender.com/api/v1/" ')).toBe(
      'https://sanova-api.onrender.com'
    );
  });
});
