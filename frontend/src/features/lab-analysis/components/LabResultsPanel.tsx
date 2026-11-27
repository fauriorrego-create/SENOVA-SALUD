import type { ReactElement } from 'react';
import {
  Alert,
  Box,
  Chip,
  Divider,
  Grid,
  Paper,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tooltip,
  Typography,
} from '@mui/material';
import AssessmentOutlinedIcon from '@mui/icons-material/AssessmentOutlined';
import ScienceOutlinedIcon from '@mui/icons-material/ScienceOutlined';
import CheckCircleOutlineRoundedIcon from '@mui/icons-material/CheckCircleOutlineRounded';
import ArrowDownwardRoundedIcon from '@mui/icons-material/ArrowDownwardRounded';
import ArrowUpwardRoundedIcon from '@mui/icons-material/ArrowUpwardRounded';
import HelpOutlineRoundedIcon from '@mui/icons-material/HelpOutlineRounded';
import GroupsOutlinedIcon from '@mui/icons-material/GroupsOutlined';
import HubOutlinedIcon from '@mui/icons-material/HubOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { EmptyState } from '../../../shared/components/EmptyState';
import { LoadingState } from '../../../shared/components/LoadingState';
import { MedicalDisclaimer } from '../../../shared/components/MedicalDisclaimer';
import type {
  LabAnalysisResponse,
  LabAnalyzedParameterResult,
  LabValueClassification,
  LabWorkspaceStatus,
} from '../types/lab.types';

interface LabResultsPanelProps {
  status: LabWorkspaceStatus;
  result: LabAnalysisResponse | null;
  error: string | null;
}

const CLASSIFICATION_STYLES: Record<
  LabValueClassification,
  { label: string; bg: string; color: string; border: string; icon: ReactElement }
> = {
  low: {
    label: 'Por debajo',
    bg: DESIGN_TOKENS.colors.warningSoft,
    color: DESIGN_TOKENS.colors.warning,
    border: 'rgba(180, 83, 9, 0.32)',
    icon: <ArrowDownwardRoundedIcon sx={{ fontSize: '0.9rem !important' }} />,
  },
  normal: {
    label: 'Dentro del intervalo',
    bg: DESIGN_TOKENS.colors.softMint,
    color: DESIGN_TOKENS.colors.emeraldDark,
    border: 'rgba(16, 185, 129, 0.36)',
    icon: <CheckCircleOutlineRoundedIcon sx={{ fontSize: '0.9rem !important' }} />,
  },
  high: {
    label: 'Elevado',
    bg: DESIGN_TOKENS.colors.errorSoft,
    color: DESIGN_TOKENS.colors.error,
    border: 'rgba(220, 38, 38, 0.30)',
    icon: <ArrowUpwardRoundedIcon sx={{ fontSize: '0.9rem !important' }} />,
  },
  indeterminate: {
    label: 'Sin rango verificado',
    bg: DESIGN_TOKENS.colors.background,
    color: DESIGN_TOKENS.colors.textSecondary,
    border: DESIGN_TOKENS.colors.borderStrong,
    icon: <HelpOutlineRoundedIcon sx={{ fontSize: '0.9rem !important' }} />,
  },
};

function computeMarkerPercent(item: LabAnalyzedParameterResult): number | null {
  if (item.referenceMax === null) {
    return null;
  }
  if (item.referenceMin === null) {
    const visualMax = Math.max(item.referenceMax * 1.5, 1);
    const rawPercent = (item.enteredValue / visualMax) * 100;
    return Math.max(4, Math.min(96, rawPercent));
  }
  const span = Math.max(item.referenceMax - item.referenceMin, 0.0001);
  const visualMin = item.referenceMin - span * 0.5;
  const visualMax = item.referenceMax + span * 0.5;
  const rawPercent = ((item.enteredValue - visualMin) / (visualMax - visualMin)) * 100;
  return Math.max(4, Math.min(96, rawPercent));
}

export function LabResultsPanel({ status, result, error }: LabResultsPanelProps) {
  if (status === 'processing') {
    return (
      <LoadingState
        title="Procesando resultados de laboratorio"
        description="Comparando los valores ingresados frente a los intervalos de referencia verificados del grupo poblacional."
      />
    );
  }

  if (status === 'error' && error) {
    return (
      <Alert severity="error" variant="outlined" role="alert">
        {error}
      </Alert>
    );
  }

  if (status === 'completed' && result) {
    const total = Math.max(result.parameters.length, 1);
    const normalCount = result.parameters.filter((p) => p.classification === 'normal').length;
    const lowCount = result.parameters.filter((p) => p.classification === 'low').length;
    const highCount = result.parameters.filter((p) => p.classification === 'high').length;
    const indetCount = result.parameters.filter((p) => p.classification === 'indeterminate').length;

    return (
      <Paper
        variant="outlined"
        className="sanova-fade-in"
        sx={{
          overflow: 'hidden',
          background: DESIGN_TOKENS.gradients.cardTealSurface,
          borderColor: 'rgba(13, 148, 136, 0.28)',
          boxShadow: DESIGN_TOKENS.shadows.card,
        }}
      >
        {/* Clinical Results Header Ribbon */}
        <Box
          sx={{
            px: { xs: 2.5, sm: 3 },
            py: 2.25,
            background: 'linear-gradient(135deg, #0F2742 0%, #0F4052 58%, #0D645B 100%)',
            color: '#FFFFFF',
            borderBottom: '3px solid #10B981',
          }}
        >
          <Stack spacing={1.25} sx={{ alignItems: 'flex-start' }}>
            <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
              <Box
                sx={{
                  width: 38,
                  height: 38,
                  borderRadius: '11px',
                  display: 'grid',
                  placeItems: 'center',
                  flexShrink: 0,
                  background: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
                  color: '#FFFFFF',
                  boxShadow: '0 8px 18px -6px rgba(16, 185, 129, 0.50)',
                }}
              >
                <AssessmentOutlinedIcon fontSize="small" />
              </Box>
              <Typography variant="h6" component="h2" sx={{ color: '#FFFFFF', lineHeight: 1.3, fontSize: '1.08rem' }}>
                Interpretación orientativa — {result.testName}
              </Typography>
            </Stack>
            <Chip
              label={
                result.mlAssessment
                  ? 'Reglas verificadas + Demo ML experimental'
                  : result.methodVersion.startsWith('deterministic-rules')
                    ? 'Reglas deterministas verificadas (sin ML activo)'
                    : result.methodVersion
              }
              size="small"
              sx={{
                bgcolor: 'rgba(209, 250, 229, 0.18)',
                color: DESIGN_TOKENS.colors.softMint,
                border: '1px solid rgba(209, 250, 229, 0.36)',
                fontWeight: 700,
              }}
            />
          </Stack>
        </Box>

        <Stack spacing={2.75} sx={{ p: { xs: 2.5, sm: 3 } }}>
          {(result.populationGroupLabel || result.context) && (
            <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 1 }}>
              {result.populationGroupLabel && (
                <Chip
                  size="small"
                  icon={<GroupsOutlinedIcon sx={{ fontSize: '0.95rem !important', color: '#FFFFFF !important' }} />}
                  label={`Grupo: ${result.populationGroupLabel}`}
                  sx={{
                    background: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
                    color: '#FFFFFF',
                    fontWeight: 700,
                  }}
                />
              )}
              {result.context && (
                <Chip
                  size="small"
                  label={`Contexto: ${result.context}`}
                  sx={{
                    bgcolor: DESIGN_TOKENS.colors.skyBlueSoft,
                    color: DESIGN_TOKENS.colors.deepNavy,
                    border: '1px solid rgba(37, 99, 235, 0.24)',
                  }}
                />
              )}
            </Stack>
          )}

          <Box
            sx={{
              p: 2,
              borderRadius: '14px',
              bgcolor: '#E9FAF3',
              border: '1px solid rgba(16, 185, 129, 0.24)',
            }}
          >
            <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 500 }}>
              {result.summary}
            </Typography>
          </Box>

          {/* Summary KPI cards + proportional stacked distribution bar */}
          <Stack spacing={1.5}>
            <Grid container spacing={1.25}>
              {[
                {
                  label: 'Dentro del rango',
                  value: normalCount,
                  color: DESIGN_TOKENS.colors.emeraldDark,
                  accent: DESIGN_TOKENS.colors.emerald,
                  bg: 'linear-gradient(160deg, #E2FAF0 0%, #FFFFFF 100%)',
                  border: 'rgba(16, 185, 129, 0.34)',
                },
                {
                  label: 'Por debajo',
                  value: lowCount,
                  color: DESIGN_TOKENS.colors.warning,
                  accent: DESIGN_TOKENS.colors.warning,
                  bg: 'linear-gradient(160deg, #FEF3C7 0%, #FFFFFF 100%)',
                  border: 'rgba(180, 83, 9, 0.28)',
                },
                {
                  label: 'Elevados',
                  value: highCount,
                  color: DESIGN_TOKENS.colors.error,
                  accent: DESIGN_TOKENS.colors.error,
                  bg: 'linear-gradient(160deg, #FEE2E2 0%, #FFFFFF 100%)',
                  border: 'rgba(220, 38, 38, 0.28)',
                },
                {
                  label: 'Sin rango',
                  value: indetCount,
                  color: DESIGN_TOKENS.colors.textSecondary,
                  accent: '#64748B',
                  bg: 'linear-gradient(160deg, #E2E8F0 0%, #FFFFFF 100%)',
                  border: DESIGN_TOKENS.colors.borderStrong,
                },
              ].map((stat) => (
                <Grid key={stat.label} size={{ xs: 6, sm: 3 }}>
                  <Box
                    sx={{
                      p: 1.5,
                      borderRadius: '14px',
                      background: stat.bg,
                      border: `1px solid ${stat.border}`,
                      borderTop: `3.5px solid ${stat.accent}`,
                      textAlign: 'center',
                      boxShadow: '0 4px 12px -8px rgba(15, 39, 66, 0.16)',
                      transition: 'transform 180ms ease, box-shadow 180ms ease',
                      '&:hover': {
                        transform: 'translateY(-2px)',
                        boxShadow: '0 8px 18px -10px rgba(15, 39, 66, 0.24)',
                      },
                    }}
                  >
                    <Typography variant="h5" sx={{ fontWeight: 800, color: stat.color }}>
                      {stat.value}
                    </Typography>
                    <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                      {stat.label}
                    </Typography>
                  </Box>
                </Grid>
              ))}
            </Grid>

            <Tooltip title="Distribución visual de los parámetros evaluados según su clasificación frente a referencias verificadas.">
              <Box
                aria-label="Distribución proporcional de parámetros evaluados"
                sx={{
                  display: 'flex',
                  height: 12,
                  borderRadius: 999,
                  overflow: 'hidden',
                  bgcolor: DESIGN_TOKENS.colors.border,
                  boxShadow: 'inset 0 1px 3px rgba(15, 39, 66, 0.14)',
                }}
              >
                {normalCount > 0 && (
                  <Box
                    sx={{
                      width: `${(normalCount / total) * 100}%`,
                      background: 'linear-gradient(90deg, #0D9488 0%, #10B981 100%)',
                      transition: 'width 400ms ease',
                    }}
                  />
                )}
                {lowCount > 0 && (
                  <Box
                    sx={{
                      width: `${(lowCount / total) * 100}%`,
                      bgcolor: DESIGN_TOKENS.colors.warning,
                      transition: 'width 400ms ease',
                    }}
                  />
                )}
                {highCount > 0 && (
                  <Box
                    sx={{
                      width: `${(highCount / total) * 100}%`,
                      bgcolor: DESIGN_TOKENS.colors.error,
                      transition: 'width 400ms ease',
                    }}
                  />
                )}
                {indetCount > 0 && (
                  <Box
                    sx={{
                      width: `${(indetCount / total) * 100}%`,
                      bgcolor: '#94A3B8',
                      transition: 'width 400ms ease',
                    }}
                  />
                )}
              </Box>
            </Tooltip>
          </Stack>

          {/* Parameter Comparison Visual Gauges */}
          <Stack spacing={1.75}>
            <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
              Comparación visual frente a intervalos de referencia
            </Typography>
            {result.parameters.map((item, idx) => {
              const marker = computeMarkerPercent(item);
              const badge = CLASSIFICATION_STYLES[item.classification];
              return (
                <Box
                  key={item.parameterId}
                  className={`sanova-stagger-${Math.min(idx + 1, 4)}`}
                  sx={{
                    p: 2.15,
                    borderRadius: '15px',
                    bgcolor: '#FFFFFF',
                    border: `1px solid ${badge.border}`,
                    borderLeft: `4px solid ${badge.color}`,
                    boxShadow: '0 6px 16px -12px rgba(15, 39, 66, 0.16)',
                    transition: 'border-color 180ms ease, transform 180ms ease, box-shadow 180ms ease',
                    '&:hover': {
                      borderColor: badge.color,
                      transform: 'translateY(-2px)',
                      boxShadow: DESIGN_TOKENS.shadows.cardHover,
                    },
                  }}
                >
                  <Stack spacing={1.1}>
                    <Stack direction="row" sx={{ justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 1 }}>
                      <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                        {item.parameterName}: {item.enteredValue} {item.unit}
                      </Typography>
                      <Chip
                        size="small"
                        icon={badge.icon}
                        label={badge.label}
                        sx={{
                          bgcolor: badge.bg,
                          color: badge.color,
                          border: `1px solid ${badge.border}`,
                          '& .MuiChip-icon': { color: badge.color },
                        }}
                      />
                    </Stack>

                    {marker !== null && item.referenceMax !== null ? (
                      <Box>
                        <Box
                          sx={{
                            position: 'relative',
                            height: 12,
                            borderRadius: 999,
                            bgcolor: '#E2E8F0',
                            overflow: 'visible',
                            my: 1.1,
                          }}
                        >
                          <Box
                            sx={{
                              position: 'absolute',
                              left: item.referenceMin === null ? '0%' : '25%',
                              width: item.referenceMin === null ? '66.6%' : '50%',
                              top: 0,
                              bottom: 0,
                              borderRadius: 999,
                              background: 'linear-gradient(90deg, rgba(13,148,136,0.46) 0%, rgba(16,185,129,0.56) 100%)',
                            }}
                          />
                          <Tooltip title={`Valor ingresado: ${item.enteredValue} ${item.unit} (${badge.label})`}>
                            <Box
                              sx={{
                                position: 'absolute',
                                left: `${marker}%`,
                                top: '50%',
                                transform: 'translate(-50%, -50%)',
                                width: 18,
                                height: 18,
                                borderRadius: '50%',
                                bgcolor: badge.color,
                                border: '3px solid #FFFFFF',
                                boxShadow: '0 3px 10px rgba(15, 39, 66, 0.38)',
                                cursor: 'pointer',
                                transition: 'transform 160ms ease',
                                '&:hover': {
                                  transform: 'translate(-50%, -50%) scale(1.2)',
                                },
                              }}
                            />
                          </Tooltip>
                        </Box>
                        <Stack direction="row" sx={{ justifyContent: 'space-between' }}>
                          <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary, fontWeight: 600 }}>
                            {item.referenceMin === null
                              ? 'Rango deseable'
                              : `Mín. ref: ${item.referenceMin} ${item.unit}`}
                          </Typography>
                          <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary, fontWeight: 600 }}>
                            {item.referenceMin === null
                              ? `Límite: < ${item.referenceMax} ${item.unit}`
                              : `Máx. ref: ${item.referenceMax} ${item.unit}`}
                          </Typography>
                        </Stack>
                      </Box>
                    ) : (
                      <Alert severity="info" variant="outlined" sx={{ py: 0.35 }}>
                        <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textPrimary }}>
                          No existe un intervalo de referencia verificado disponible para este parámetro en el grupo poblacional seleccionado.
                        </Typography>
                      </Alert>
                    )}

                    <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                      {item.observation}
                    </Typography>
                  </Stack>
                </Box>
              );
            })}
          </Stack>

          {/* Summary Table with Navy Header */}
          <TableContainer
            component={Paper}
            variant="outlined"
            sx={{
              borderRadius: '14px',
              overflowX: 'auto',
              borderColor: 'rgba(15, 39, 66, 0.16)',
            }}
          >
            <Table size="small" aria-label="Tabla de resultados de laboratorio">
              <TableHead>
                <TableRow sx={{ bgcolor: DESIGN_TOKENS.colors.deepNavy }}>
                  <TableCell sx={{ fontWeight: 700, color: '#FFFFFF' }}>Parámetro</TableCell>
                  <TableCell sx={{ fontWeight: 700, color: '#FFFFFF' }}>Valor</TableCell>
                  <TableCell sx={{ fontWeight: 700, color: '#FFFFFF' }}>Intervalo aplicable</TableCell>
                  <TableCell sx={{ fontWeight: 700, color: '#FFFFFF' }}>Clasificación</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {result.parameters.map((item, idx) => {
                  const badge = CLASSIFICATION_STYLES[item.classification];
                  return (
                    <TableRow
                      key={item.parameterId}
                      sx={{
                        bgcolor: idx % 2 === 0 ? '#FFFFFF' : '#F4F8FC',
                        '&:hover': { bgcolor: '#EAF3FF' },
                      }}
                    >
                      <TableCell sx={{ fontWeight: 600, color: DESIGN_TOKENS.colors.deepNavy }}>
                        {item.parameterName}
                      </TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>
                        {item.enteredValue} {item.unit}
                      </TableCell>
                      <TableCell>
                        {item.referenceMax !== null
                          ? item.referenceMin === null
                            ? `< ${item.referenceMax} ${item.unit}`
                            : `${item.referenceMin} – ${item.referenceMax} ${item.unit}`
                          : 'No disponible'}
                      </TableCell>
                      <TableCell>
                        <Chip
                          size="small"
                          label={badge.label}
                          sx={{ bgcolor: badge.bg, color: badge.color, border: `1px solid ${badge.border}` }}
                        />
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </TableContainer>

          {/* Separated Experimental ML Section */}
          {result.mlAssessment && (
            <>
              <Divider />
              <Box
                sx={{
                  overflow: 'hidden',
                  borderRadius: '18px',
                  background: 'linear-gradient(155deg, #0F2742 0%, #14375C 60%, #103F5C 100%)',
                  color: '#FFFFFF',
                  border: '1px solid rgba(56, 189, 248, 0.36)',
                  boxShadow: '0 16px 34px -18px rgba(9, 26, 46, 0.72)',
                  p: 2.5,
                }}
              >
                <Stack spacing={1.5}>
                  <Stack direction="row" sx={{ justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 1 }}>
                    <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                      <HubOutlinedIcon sx={{ fontSize: 19, color: DESIGN_TOKENS.colors.skyBlue }} />
                      <Typography variant="subtitle2" sx={{ color: '#FFFFFF', fontWeight: 700 }}>
                        Estimación experimental por Machine Learning (separada de reglas deterministas)
                      </Typography>
                    </Stack>
                    <Chip
                      size="small"
                      label={`Experimental · ${result.mlAssessment.modelName} v${result.mlAssessment.modelVersion}`}
                      sx={{
                        bgcolor: 'rgba(56, 189, 248, 0.18)',
                        color: '#E0F2FE',
                        border: '1px solid rgba(56, 189, 248, 0.38)',
                      }}
                    />
                  </Stack>

                  <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.softMint, fontWeight: 700 }}>
                    {result.mlAssessment.patternLabel}
                    {result.mlAssessment.probability !== null
                      ? ` · Índice estadístico experimental${result.mlAssessment.calibrated ? ' (calibrado en NHANES)' : ''}: ${(result.mlAssessment.probability * 100).toFixed(1)}%`
                      : ''}
                  </Typography>

                  {result.mlAssessment.probability !== null && (
                    <Box
                      sx={{
                        height: 11,
                        borderRadius: 999,
                        bgcolor: 'rgba(255, 255, 255, 0.14)',
                        overflow: 'hidden',
                      }}
                    >
                      <Box
                        sx={{
                          width: `${Math.max(2, Math.min(100, result.mlAssessment.probability * 100))}%`,
                          height: '100%',
                          borderRadius: 999,
                          background: 'linear-gradient(90deg, #2563EB 0%, #38BDF8 55%, #10B981 100%)',
                          boxShadow: '0 0 12px rgba(56, 189, 248, 0.55)',
                          transition: 'width 460ms cubic-bezier(0.22, 1, 0.36, 1)',
                        }}
                      />
                    </Box>
                  )}

                  <Typography variant="body2" sx={{ color: 'rgba(241, 245, 249, 0.90)' }}>
                    {result.mlAssessment.summary}
                  </Typography>

                  {result.mlAssessment.limitations.length > 0 && (
                    <Box
                      sx={{
                        p: 1.5,
                        borderRadius: '12px',
                        bgcolor: 'rgba(255, 255, 255, 0.06)',
                        border: '1px solid rgba(148, 163, 184, 0.22)',
                      }}
                    >
                      <Stack spacing={0.5}>
                        {result.mlAssessment.limitations.map((lim) => (
                          <Typography key={lim} variant="caption" sx={{ color: 'rgba(226, 232, 240, 0.86)' }}>
                            • {lim}
                          </Typography>
                        ))}
                      </Stack>
                    </Box>
                  )}

                  <Alert
                    severity="info"
                    variant="outlined"
                    sx={{
                      py: 0.6,
                      '&.MuiAlert-outlined.MuiAlert-colorInfo': {
                        backgroundColor: 'rgba(15, 39, 66, 0.72)',
                        borderColor: 'rgba(56, 189, 248, 0.44)',
                        borderLeftColor: DESIGN_TOKENS.colors.skyBlue,
                        color: '#F1F5F9',
                        '& .MuiAlert-icon': { color: DESIGN_TOKENS.colors.skyBlue },
                      },
                    }}
                  >
                    <Typography variant="caption" sx={{ color: '#F1F5F9', fontWeight: 500 }}>
                      {result.mlAssessment.disclaimer}
                    </Typography>
                  </Alert>
                </Stack>
              </Box>
            </>
          )}

          {result.observations.length > 0 && (
            <>
              <Divider />
              <Box
                sx={{
                  p: 2,
                  borderRadius: '14px',
                  bgcolor: '#FFFFFF',
                  border: '1px solid rgba(13, 148, 136, 0.22)',
                }}
              >
                <Stack spacing={0.75}>
                  <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                    Observaciones orientativas
                  </Typography>
                  {result.observations.map((obs) => (
                    <Typography key={obs} variant="body2" sx={{ color: DESIGN_TOKENS.colors.textPrimary }}>
                      • {obs}
                    </Typography>
                  ))}
                </Stack>
              </Box>
            </>
          )}

          {result.limitations.length > 0 && (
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
                {result.limitations.map((lim) => (
                  <Typography key={lim} variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                    • {lim}
                  </Typography>
                ))}
              </Stack>
            </Box>
          )}

          <MedicalDisclaimer compact />
        </Stack>
      </Paper>
    );
  }

  return (
    <EmptyState
      icon={<ScienceOutlinedIcon />}
      title="Resultados listos para mostrarse aquí"
      description="Seleccione un examen, indique la edad en días, meses o años para detectar el grupo poblacional, ingrese los valores y ejecute el análisis para visualizar barras comparativas y observaciones."
    />
  );
}
