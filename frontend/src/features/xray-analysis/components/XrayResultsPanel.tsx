import {
  Alert,
  AlertTitle,
  Box,
  Chip,
  Divider,
  Grid,
  LinearProgress,
  Paper,
  Stack,
  Tooltip,
  Typography,
} from '@mui/material';
import AssessmentOutlinedIcon from '@mui/icons-material/AssessmentOutlined';
import CloudOffOutlinedIcon from '@mui/icons-material/CloudOffOutlined';
import ImageSearchOutlinedIcon from '@mui/icons-material/ImageSearchOutlined';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import VisibilityOutlinedIcon from '@mui/icons-material/VisibilityOutlined';
import RadarOutlinedIcon from '@mui/icons-material/RadarOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { EmptyState } from '../../../shared/components/EmptyState';
import { LoadingState } from '../../../shared/components/LoadingState';
import { MedicalDisclaimer } from '../../../shared/components/MedicalDisclaimer';
import type { XrayAnalysisResponse, XrayWorkspaceStatus } from '../types/xray.types';

interface XrayResultsPanelProps {
  status: XrayWorkspaceStatus;
  result: XrayAnalysisResponse | null;
  error: string | null;
  isAnalysisServiceReady: boolean;
  isCatalogAvailable?: boolean;
  isModelOperational?: boolean;
  isPopulationSupportedForAi?: boolean;
  populationLabel?: string | null;
}

export function XrayResultsPanel({
  status,
  result,
  error,
  isAnalysisServiceReady,
  isCatalogAvailable = false,
  isModelOperational = false,
  isPopulationSupportedForAi = true,
  populationLabel = null,
}: XrayResultsPanelProps) {
  if (status === 'validating') {
    return (
      <LoadingState
        title="Validando radiografía de tórax"
        description="Comprobando formato, ausencia de color fotográfico, integridad y estructura anatómica torácica."
      />
    );
  }

  if (status === 'processing') {
    return (
      <LoadingState
        title="Ejecutando inferencia con DenseNet-121"
        description="Preprocesando la imagen en memoria (sin metadatos EXIF) y evaluando los 4 hallazgos torácicos autorizados."
      />
    );
  }

  if (status === 'completed' && result) {
    const sorted = [...result.findings].sort((a, b) => b.score - a.score);

    return (
      <Paper
        variant="outlined"
        className="sanova-fade-in"
        sx={{
          overflow: 'hidden',
          background: DESIGN_TOKENS.gradients.cardBlueSurface,
          borderColor: 'rgba(37, 99, 235, 0.26)',
          boxShadow: DESIGN_TOKENS.shadows.card,
        }}
      >
        {/* Header ribbon */}
        <Box
          sx={{
            px: { xs: 2.5, sm: 3 },
            py: 2.25,
            background: 'linear-gradient(135deg, #0F2742 0%, #173A61 62%, #0E4564 100%)',
            color: '#FFFFFF',
            borderBottom: '3px solid #38BDF8',
          }}
        >
          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            spacing={1.25}
            sx={{ justifyContent: 'space-between', alignItems: { xs: 'flex-start', sm: 'center' } }}
          >
            <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
              <Box
                sx={{
                  width: 40,
                  height: 40,
                  borderRadius: '12px',
                  display: 'grid',
                  placeItems: 'center',
                  background: 'linear-gradient(135deg, #2563EB 0%, #38BDF8 100%)',
                  color: '#FFFFFF',
                  boxShadow: '0 8px 18px -6px rgba(56, 189, 248, 0.55)',
                }}
              >
                <AssessmentOutlinedIcon fontSize="small" />
              </Box>
              <Box>
                <Typography variant="h6" component="h2" sx={{ color: '#FFFFFF', lineHeight: 1.2 }}>
                  Resultados orientativos
                </Typography>
                {result.populationGroupLabel && (
                  <Typography variant="caption" sx={{ color: '#BAE6FD', fontWeight: 600 }}>
                    Población: {result.populationGroupLabel}
                  </Typography>
                )}
              </Box>
            </Stack>
            <Chip
              label={`${result.modelName} · v${result.modelVersion}`}
              size="small"
              sx={{
                bgcolor: 'rgba(56, 189, 248, 0.18)',
                color: '#E0F2FE',
                border: '1px solid rgba(56, 189, 248, 0.40)',
                fontWeight: 700,
              }}
            />
          </Stack>
        </Box>

        <Stack spacing={2.75} sx={{ p: { xs: 2.5, sm: 3 } }}>
          <Box
            sx={{
              p: 2,
              borderRadius: '14px',
              bgcolor: '#EAF3FF',
              border: '1px solid rgba(37, 99, 235, 0.20)',
            }}
          >
            <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 500 }}>
              {result.summary}
            </Typography>
          </Box>

          {/* Visual comparative bar chart (non-diagnostic model scores) */}
          <Box
            sx={{
              p: { xs: 2, sm: 2.5 },
              borderRadius: '18px',
              bgcolor: DESIGN_TOKENS.colors.deepNavy,
              color: '#FFFFFF',
              border: '1px solid rgba(56, 189, 248, 0.34)',
              boxShadow: '0 16px 36px -18px rgba(9, 26, 46, 0.72)',
              backgroundImage:
                'radial-gradient(circle at 90% 10%, rgba(56, 189, 248, 0.28), transparent 46%), radial-gradient(circle at 12% 90%, rgba(16, 185, 129, 0.20), transparent 46%)',
            }}
          >
            <Stack spacing={2}>
              <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 1 }}>
                <Stack direction="row" spacing={0.85} sx={{ alignItems: 'center' }}>
                  <RadarOutlinedIcon sx={{ fontSize: 19, color: DESIGN_TOKENS.colors.skyBlue }} />
                  <Typography variant="subtitle2" sx={{ color: '#FFFFFF', fontWeight: 700 }}>
                    Perfil comparativo de puntuaciones del modelo
                  </Typography>
                  <Tooltip title="Cada barra muestra la puntuación numérica relativa del modelo preentrenado (0–100 %). No representa probabilidad clínica calibrada ni diagnóstico confirmado.">
                    <InfoOutlinedIcon sx={{ fontSize: 16, color: DESIGN_TOKENS.colors.skyBlue, cursor: 'help' }} />
                  </Tooltip>
                </Stack>
                <Chip
                  size="small"
                  label="Salida numérica no calibrada"
                  sx={{
                    bgcolor: 'rgba(56, 189, 248, 0.18)',
                    color: '#E0F2FE',
                    border: '1px solid rgba(56, 189, 248, 0.40)',
                    fontSize: '0.71rem',
                  }}
                />
              </Stack>

              <Stack spacing={1.25}>
                {sorted.map((finding, idx) => {
                  const pct = Math.max(0, Math.min(100, finding.score * 100));
                  const barFill =
                    idx === 0
                      ? 'linear-gradient(90deg, #2563EB 0%, #38BDF8 100%)'
                      : 'linear-gradient(90deg, #0D9488 0%, #10B981 100%)';
                  return (
                    <Box
                      key={`chart-${finding.id}`}
                      sx={{
                        px: 1.5,
                        py: 1.1,
                        borderRadius: '11px',
                        bgcolor: 'rgba(255, 255, 255, 0.05)',
                        border: '1px solid rgba(255, 255, 255, 0.08)',
                        transition: 'background-color 180ms ease, border-color 180ms ease',
                        '&:hover': {
                          bgcolor: 'rgba(56, 189, 248, 0.12)',
                          borderColor: 'rgba(56, 189, 248, 0.36)',
                        },
                      }}
                    >
                      <Stack direction="row" sx={{ justifyContent: 'space-between', mb: 0.65 }}>
                        <Typography variant="caption" sx={{ color: '#F8FAFC', fontWeight: 700 }}>
                          {finding.label}
                        </Typography>
                        <Typography
                          variant="caption"
                          sx={{
                            color: idx === 0 ? DESIGN_TOKENS.colors.skyBlue : DESIGN_TOKENS.colors.softMint,
                            fontWeight: 800,
                          }}
                        >
                          {pct.toFixed(1)}%
                        </Typography>
                      </Stack>
                      <Box
                        sx={{
                          height: 11,
                          borderRadius: 999,
                          bgcolor: 'rgba(255, 255, 255, 0.12)',
                          overflow: 'hidden',
                        }}
                      >
                        <Box
                          sx={{
                            width: `${Math.max(pct, 2)}%`,
                            height: '100%',
                            borderRadius: 999,
                            background: barFill,
                            boxShadow:
                              idx === 0
                                ? '0 0 12px rgba(56, 189, 248, 0.55)'
                                : '0 0 10px rgba(16, 185, 129, 0.45)',
                            transition: 'width 480ms cubic-bezier(0.22, 1, 0.36, 1)',
                          }}
                        />
                      </Box>
                    </Box>
                  );
                })}
              </Stack>
            </Stack>
          </Box>

          <Divider />

          <Stack spacing={1.75}>
            <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
              Detalle de hallazgos evaluados ({result.xrayType})
            </Typography>

            <Grid container spacing={2}>
              {sorted.map((finding, idx) => {
                const boundedScore = Math.max(0, Math.min(1, finding.score));
                const scoreDisplay = `${(boundedScore * 100).toFixed(1)}%`;
                const isLead = idx === 0;

                return (
                  <Grid key={finding.id} size={{ xs: 12, sm: 6 }} className={`sanova-stagger-${Math.min(idx + 1, 4)}`}>
                    <Box
                      sx={{
                        p: 2.25,
                        height: '100%',
                        borderRadius: '16px',
                        background: isLead
                          ? 'linear-gradient(145deg, #FFFFFF 0%, #EAF3FF 100%)'
                          : 'linear-gradient(145deg, #FFFFFF 0%, #EFFBF7 100%)',
                        border: `1px solid ${isLead ? 'rgba(37, 99, 235, 0.28)' : 'rgba(13, 148, 136, 0.22)'}`,
                        borderLeft: `4px solid ${isLead ? DESIGN_TOKENS.colors.primaryBlue : DESIGN_TOKENS.colors.medicalTeal}`,
                        boxShadow: '0 6px 18px -12px rgba(15, 39, 66, 0.16)',
                        transition: 'border-color 200ms ease, transform 200ms ease, box-shadow 200ms ease',
                        '&:hover': {
                          borderColor: isLead ? DESIGN_TOKENS.colors.primaryBlue : DESIGN_TOKENS.colors.emerald,
                          transform: 'translateY(-3px)',
                          boxShadow: DESIGN_TOKENS.shadows.cardHover,
                        },
                      }}
                    >
                      <Stack spacing={1.2}>
                        <Stack
                          direction="row"
                          sx={{ justifyContent: 'space-between', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}
                        >
                          <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 800 }}>
                            {finding.label}
                          </Typography>
                          <Chip
                            label={
                              finding.isCalibratedProbability
                                ? `Probabilidad calibrada: ${scoreDisplay}`
                                : `Puntuación del modelo: ${scoreDisplay}`
                            }
                            size="small"
                            sx={{
                              bgcolor: isLead ? DESIGN_TOKENS.colors.skyBlueSoft : DESIGN_TOKENS.colors.softMint,
                              color: isLead ? DESIGN_TOKENS.colors.primaryBlue : DESIGN_TOKENS.colors.emeraldDark,
                              border: `1px solid ${
                                isLead ? 'rgba(37, 99, 235, 0.26)' : 'rgba(16, 185, 129, 0.34)'
                              }`,
                              fontWeight: 700,
                            }}
                          />
                        </Stack>

                        <LinearProgress
                          variant="determinate"
                          value={boundedScore * 100}
                          sx={{
                            height: 9,
                            borderRadius: 999,
                            bgcolor: 'rgba(15, 39, 66, 0.10)',
                            '& .MuiLinearProgress-bar': {
                              borderRadius: 999,
                              background: isLead
                                ? 'linear-gradient(90deg, #2563EB 0%, #38BDF8 100%)'
                                : 'linear-gradient(90deg, #0D9488 0%, #10B981 100%)',
                            },
                          }}
                        />

                        {finding.description && (
                          <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                            {finding.description}
                          </Typography>
                        )}

                        {!finding.isCalibratedProbability && (
                          <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary, fontWeight: 500 }}>
                            Puntuación numérica relativa; no equivale a probabilidad clínica ni a
                            diagnóstico confirmado.
                          </Typography>
                        )}
                      </Stack>
                    </Box>
                  </Grid>
                );
              })}
            </Grid>
          </Stack>

          {result.limitations.length > 0 && (
            <>
              <Divider />
              <Box
                sx={{
                  p: 2,
                  borderRadius: '14px',
                  bgcolor: '#F1F5F9',
                  border: `1px solid ${DESIGN_TOKENS.colors.border}`,
                }}
              >
                <Stack spacing={0.75}>
                  <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                    Limitaciones del análisis
                  </Typography>
                  {result.limitations.map((limitation) => (
                    <Typography
                      key={limitation}
                      variant="body2"
                      sx={{ color: DESIGN_TOKENS.colors.textSecondary }}
                    >
                      • {limitation}
                    </Typography>
                  ))}
                </Stack>
              </Box>
            </>
          )}

          <MedicalDisclaimer compact />
        </Stack>
      </Paper>
    );
  }

  if (status === 'error' && error) {
    return (
      <Alert severity="error" variant="outlined" role="alert" sx={{ borderLeftWidth: 4 }}>
        <AlertTitle sx={{ fontWeight: 700 }}>
          Imagen rechazada · No corresponde a una radiografía de tórax válida
        </AlertTitle>
        {error}
      </Alert>
    );
  }

  if (!isPopulationSupportedForAi) {
    return (
      <Paper
        variant="outlined"
        className="sanova-fade-in"
        sx={{
          overflow: 'hidden',
          background: 'linear-gradient(145deg, #FFFFFF 0%, #EDF6FF 100%)',
          borderColor: 'rgba(56, 189, 248, 0.45)',
          borderLeft: `4px solid ${DESIGN_TOKENS.colors.skyBlue}`,
          boxShadow: DESIGN_TOKENS.shadows.card,
        }}
      >
        <Stack spacing={1.5} sx={{ p: 3 }}>
          <Stack direction="row" spacing={1.5} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 44,
                height: 44,
                borderRadius: '12px',
                display: 'grid',
                placeItems: 'center',
                background: 'linear-gradient(135deg, #0F2742 0%, #2563EB 100%)',
                color: DESIGN_TOKENS.colors.skyBlue,
                boxShadow: '0 8px 18px -8px rgba(15, 39, 66, 0.45)',
              }}
            >
              <VisibilityOutlinedIcon fontSize="small" />
            </Box>
            <Box>
              <Typography variant="subtitle1" sx={{ fontWeight: 700, color: DESIGN_TOKENS.colors.deepNavy }}>
                Modo de inspección visual clínica ({populationLabel ?? 'Población pediátrica/neonatal'})
              </Typography>
              <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.primaryBlue, fontWeight: 600 }}>
                Inferencia automatizada desactivada responsablemente para evitar extrapolación
              </Typography>
            </Box>
          </Stack>
          <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textPrimary }}>
            El visor de radiografías permanece completamente operativo (zoom, desplazamiento, ajuste
            y pantalla ampliada) para la imagen cargada. El modelo TorchXRayVision DenseNet-121 no
            cuenta con validación pediátrica ni neonatal y por ello Sanova restringe su inferencia a
            adultos y adultos mayores (≥ 18 años).
          </Typography>
        </Stack>
      </Paper>
    );
  }

  if (status === 'service_unavailable' || !isAnalysisServiceReady) {
    return (
      <Paper
        variant="outlined"
        sx={{
          p: 3,
          background: DESIGN_TOKENS.gradients.cardBlueSurface,
          borderColor: 'rgba(37, 99, 235, 0.20)',
        }}
      >
        <Stack spacing={1.5}>
          <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 38,
                height: 38,
                borderRadius: '10px',
                display: 'grid',
                placeItems: 'center',
                bgcolor: DESIGN_TOKENS.colors.background,
                color: DESIGN_TOKENS.colors.deepNavy,
              }}
            >
              <CloudOffOutlinedIcon fontSize="small" />
            </Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 700, color: DESIGN_TOKENS.colors.deepNavy }}>
              Panel de resultados preparado para inferencia real
            </Typography>
          </Stack>
          <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
            {error ||
              'Aquí se mostrarán los hallazgos orientativos, puntuaciones del modelo, versión y limitaciones cuando el servicio se encuentre disponible.'}
          </Typography>
          <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 1, pt: 0.5 }}>
            <Chip
              size="small"
              label={isCatalogAvailable ? 'Catálogo: disponible' : 'Catálogo: pendiente'}
              sx={{
                bgcolor: isCatalogAvailable ? DESIGN_TOKENS.colors.softMint : DESIGN_TOKENS.colors.background,
                color: isCatalogAvailable ? DESIGN_TOKENS.colors.emeraldDark : DESIGN_TOKENS.colors.textSecondary,
              }}
            />
            <Chip
              size="small"
              label={isModelOperational ? 'Modelo IA: disponible' : 'Modelo IA: pendiente'}
              sx={{
                bgcolor: isModelOperational ? DESIGN_TOKENS.colors.softMint : DESIGN_TOKENS.colors.background,
                color: isModelOperational ? DESIGN_TOKENS.colors.emeraldDark : DESIGN_TOKENS.colors.textSecondary,
              }}
            />
          </Stack>
        </Stack>
      </Paper>
    );
  }

  return (
    <EmptyState
      icon={<ImageSearchOutlinedIcon />}
      title="Esperando inicio del análisis"
      description="Cargue una radiografía JPG o PNG (o seleccione una muestra pública de demostración), indique la edad opcional y seleccione el tipo de estudio para consultar hallazgos orientativos."
    />
  );
}
