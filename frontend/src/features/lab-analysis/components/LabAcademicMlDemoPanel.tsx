import { useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Chip,
  Paper,
  Stack,
  Tab,
  Tabs,
  Typography,
} from '@mui/material';
import ScienceOutlinedIcon from '@mui/icons-material/ScienceOutlined';
import GroupsOutlinedIcon from '@mui/icons-material/GroupsOutlined';
import PlayArrowRoundedIcon from '@mui/icons-material/PlayArrowRounded';
import { DESIGN_TOKENS } from '../../../app/tokens';
import type { LabAcademicDemoPreset, LabRulesDemoPreset } from '../types/lab.types';

export const LAB_RULES_POPULATION_DEMO_PRESETS: LabRulesDemoPreset[] = [
  {
    id: 'rules-newborn-cbc',
    title: 'Recién nacido · 10 días (Hemograma)',
    populationTag: 'Recién nacido',
    subtitle: 'Hb 17.8 g/dL, WBC 16.5 ×10³/µL · Rangos neonatales verificados (reglas deterministas)',
    testKeyword: 'hemograma',
    contextMatch: 'Recién nacido (0–28 días)',
    ageValue: 10,
    ageUnit: 'days',
    valuesByKeyword: {
      hemoglobina: 17.8,
      rojos: 5.1,
      blancos: 16.5,
      plaquetas: 290,
      hematocrito: 53,
    },
  },
  {
    id: 'rules-newborn-metabolic-honest',
    title: 'Recién nacido · 10 días (Perfil metabólico — transparencia)',
    populationTag: 'Sin rango lipídico neonatal',
    subtitle: 'Evalúa creatinina neonatal (0.65 mg/dL) e informa sin inventar rangos en lípidos/glucosa en ayunas',
    testKeyword: 'metab',
    contextMatch: 'Recién nacido (0–28 días)',
    ageValue: 10,
    ageUnit: 'days',
    valuesByKeyword: {
      glucosa: 65,
      colesterol: 110,
      triglic: 70,
      creatinina: 0.65,
    },
  },
  {
    id: 'rules-child-metabolic',
    title: 'Niño · 8 años (Perfil metabólico NHLBI)',
    populationTag: 'Niño',
    subtitle: 'Colesterol 176 y triglicéridos 84 mg/dL · Límites pediátricos NHLBI (< 170 / < 75)',
    testKeyword: 'metab',
    contextMatch: 'Niño (2–11 años, ayuno ≥ 8 h)',
    ageValue: 8,
    ageUnit: 'years',
    valuesByKeyword: {
      glucosa: 88,
      colesterol: 176,
      triglic: 84,
      creatinina: 0.52,
    },
  },
  {
    id: 'rules-adolescent-cbc',
    title: 'Adolescente femenino · 15 años (Hemograma)',
    populationTag: 'Adolescente',
    subtitle: 'Hb 11.2 g/dL por debajo del rango adolescente (12.0–16.0 g/dL)',
    testKeyword: 'hemograma',
    contextMatch: 'Adolescente femenino (12–17 años)',
    ageValue: 15,
    ageUnit: 'years',
    valuesByKeyword: {
      hemoglobina: 11.2,
      rojos: 4.3,
      blancos: 6.8,
      plaquetas: 265,
      hematocrito: 34.5,
    },
  },
  {
    id: 'rules-older-adult-metabolic',
    title: 'Adulto mayor · 72 años (Perfil metabólico)',
    populationTag: 'Adulto mayor',
    subtitle: 'Reglas verificadas con nota geriátrica sobre creatinina sérica y masa muscular',
    testKeyword: 'metab',
    contextMatch: 'Adulto mayor masculino (≥ 60 años, ayuno ≥ 8 h)',
    ageValue: 72,
    ageUnit: 'years',
    valuesByKeyword: {
      glucosa: 108,
      colesterol: 192,
      triglic: 138,
      creatinina: 1.15,
    },
  },
];

export const LAB_ACADEMIC_ML_DEMO_PRESETS: LabAcademicDemoPreset[] = [
  {
    id: 'demo-young-in-range',
    title: 'Caso sintético 1 · Adulto 32 años',
    subtitle: 'Perfil en rango (Masc., ayuno ≥ 8 h) · Índice continuo bajo esperado',
    contextKeyword: 'masculino',
    ageYears: 32,
    valuesByParameterKeyword: {
      glucosa: 88,
      colesterol: 172,
      trigliceridos: 95,
      creatinina: 0.92,
    },
  },
  {
    id: 'demo-mid-elevated-lipids',
    title: 'Caso sintético 2 · Adulto 54 años',
    subtitle: 'Colesterol 215 y triglicéridos 210 mg/dL · Reglas + índice continuo NHANES',
    contextKeyword: 'masculino',
    ageYears: 54,
    valuesByParameterKeyword: {
      glucosa: 98,
      colesterol: 215,
      trigliceridos: 210,
      creatinina: 1.05,
    },
  },
  {
    id: 'demo-elderly-over80',
    title: 'Caso sintético 3 · Adulto 85 años (> 80)',
    subtitle: 'Control de no extrapolación NHANES (reglas activas · ML bloqueado fuera de dominio)',
    contextKeyword: 'femenino',
    ageYears: 85,
    valuesByParameterKeyword: {
      glucosa: 92,
      colesterol: 185,
      trigliceridos: 120,
      creatinina: 0.95,
    },
  },
];

interface LabAcademicMlDemoPanelProps {
  isMlDemoAvailable: boolean;
  isRulesAvailable?: boolean;
  isBusy: boolean;
  activePresetId: string | null;
  onRunPreset: (preset: LabAcademicDemoPreset) => void;
  onRunRulesPreset?: (preset: LabRulesDemoPreset) => void;
}

export function LabAcademicMlDemoPanel({
  isMlDemoAvailable,
  isRulesAvailable = true,
  isBusy,
  activePresetId,
  onRunPreset,
  onRunRulesPreset,
}: LabAcademicMlDemoPanelProps) {
  const [activeTab, setActiveTab] = useState<'ml' | 'rules'>('ml');

  return (
    <Paper
      variant="outlined"
      sx={{
        overflow: 'hidden',
        background:
          activeTab === 'ml'
            ? DESIGN_TOKENS.gradients.cardBlueSurface
            : DESIGN_TOKENS.gradients.cardTealSurface,
        borderColor:
          activeTab === 'ml' ? 'rgba(37, 99, 235, 0.28)' : 'rgba(13, 148, 136, 0.28)',
        boxShadow: DESIGN_TOKENS.shadows.card,
      }}
    >
      {/* Panel Header */}
      <Box
        sx={{
          px: { xs: 2.5, sm: 3 },
          py: 2,
          background:
            activeTab === 'ml'
              ? 'linear-gradient(135deg, #0F2742 0%, #1B426F 100%)'
              : 'linear-gradient(135deg, #0F2742 0%, #0D5E57 100%)',
          color: '#FFFFFF',
          borderBottom: `3px solid ${activeTab === 'ml' ? DESIGN_TOKENS.colors.skyBlue : DESIGN_TOKENS.colors.emerald}`,
          transition: 'background 240ms ease',
        }}
      >
        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          sx={{ justifyContent: 'space-between', alignItems: { xs: 'flex-start', sm: 'center' }, gap: 1.25 }}
        >
          <Stack direction="row" spacing={1.15} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 34,
                height: 34,
                borderRadius: '10px',
                display: 'grid',
                placeItems: 'center',
                bgcolor:
                  activeTab === 'ml' ? 'rgba(56, 189, 248, 0.18)' : 'rgba(16, 185, 129, 0.22)',
                border: `1px solid ${
                  activeTab === 'ml' ? 'rgba(56, 189, 248, 0.36)' : 'rgba(209, 250, 229, 0.36)'
                }`,
                color: activeTab === 'ml' ? DESIGN_TOKENS.colors.skyBlue : DESIGN_TOKENS.colors.softMint,
                flexShrink: 0,
              }}
            >
              {activeTab === 'ml' ? (
                <ScienceOutlinedIcon fontSize="small" />
              ) : (
                <GroupsOutlinedIcon fontSize="small" />
              )}
            </Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 700, color: '#FFFFFF', lineHeight: 1.3 }}>
              Demostración académica controlada de Machine Learning y grupos poblacionales
            </Typography>
          </Stack>
          <Chip
            size="small"
            label={
              activeTab === 'ml'
                ? isMlDemoAvailable
                  ? 'Experimental · NHANES 18–80'
                  : 'ML experimental no disponible'
                : 'Reglas deterministas · 5 grupos'
            }
            sx={{
              bgcolor:
                activeTab === 'ml' ? 'rgba(56, 189, 248, 0.18)' : 'rgba(209, 250, 229, 0.18)',
              color: activeTab === 'ml' ? '#E0F2FE' : DESIGN_TOKENS.colors.softMint,
              border: `1px solid ${
                activeTab === 'ml' ? 'rgba(56, 189, 248, 0.38)' : 'rgba(209, 250, 229, 0.38)'
              }`,
              fontWeight: 700,
              flexShrink: 0,
            }}
          />
        </Stack>
      </Box>

      <Stack spacing={2.25} sx={{ p: { xs: 2.25, sm: 2.75 } }}>
        {/* Pill segmented tab strip */}
        <Box
          sx={{
            p: 0.6,
            borderRadius: '14px',
            bgcolor: 'rgba(15, 39, 66, 0.06)',
            border: `1px solid ${DESIGN_TOKENS.colors.border}`,
          }}
        >
          <Tabs
            value={activeTab}
            onChange={(_, next: 'ml' | 'rules') => setActiveTab(next)}
            variant="scrollable"
            scrollButtons="auto"
            aria-label="Tipo de demostración académica de laboratorio"
            slotProps={{ indicator: { sx: { display: 'none' } } }}
            sx={{
              minHeight: 40,
              '& .MuiTab-root': {
                minHeight: 38,
                py: 0.75,
                px: 2,
                borderRadius: '10px',
                textTransform: 'none',
                fontWeight: 700,
                color: DESIGN_TOKENS.colors.textSecondary,
                transition: 'all 180ms ease',
                '&.Mui-selected': {
                  bgcolor: '#FFFFFF',
                  color: DESIGN_TOKENS.colors.deepNavy,
                  boxShadow: '0 4px 12px -6px rgba(15, 39, 66, 0.24)',
                },
              },
            }}
          >
            <Tab value="ml" label="Demo Machine Learning (NHANES 18–80)" />
            <Tab value="rules" label="Ejemplos de reglas por grupo etario (0–110)" />
          </Tabs>
        </Box>

        {activeTab === 'ml' ? (
          <>
            <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
              Los valores ingresados manualmente se evalúan mediante reglas deterministas. Estos
              casos sintéticos ejecutan el modelo candidato de Logistic Regression calibrada (CDC
              NHANES 2021–2023) con salida continua sin clasificación binaria ni bandas arbitrarias.
            </Typography>

            <Stack spacing={1.35}>
              {LAB_ACADEMIC_ML_DEMO_PRESETS.map((preset) => {
                const isSelected = activePresetId === preset.id;
                return (
                  <Box
                    key={preset.id}
                    sx={{
                      p: 1.85,
                      borderRadius: '14px',
                      background: isSelected
                        ? 'linear-gradient(135deg, #E2EEFE 0%, #EFF6FF 100%)'
                        : '#FFFFFF',
                      border: `1px solid ${
                        isSelected ? DESIGN_TOKENS.colors.primaryBlue : 'rgba(37, 99, 235, 0.18)'
                      }`,
                      borderLeft: `4px solid ${
                        isSelected ? DESIGN_TOKENS.colors.primaryBlue : DESIGN_TOKENS.colors.skyBlue
                      }`,
                      boxShadow: isSelected
                        ? '0 8px 20px -12px rgba(37, 99, 235, 0.42)'
                        : '0 3px 10px -8px rgba(15, 39, 66, 0.14)',
                      transition: 'all 180ms ease',
                      '&:hover': {
                        borderColor: DESIGN_TOKENS.colors.primaryBlue,
                        transform: 'translateY(-1.5px)',
                      },
                    }}
                  >
                    <Stack
                      direction={{ xs: 'column', sm: 'row' }}
                      spacing={1.25}
                      sx={{ justifyContent: 'space-between', alignItems: { xs: 'stretch', sm: 'center' } }}
                    >
                      <Box>
                        <Typography
                          variant="subtitle2"
                          sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}
                        >
                          {preset.title}
                        </Typography>
                        <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                          {preset.subtitle}
                        </Typography>
                      </Box>
                      <Button
                        size="small"
                        variant={isSelected ? 'contained' : 'outlined'}
                        color="primary"
                        startIcon={<PlayArrowRoundedIcon fontSize="small" />}
                        disabled={!isMlDemoAvailable || isBusy}
                        onClick={() => onRunPreset(preset)}
                        sx={{ flexShrink: 0 }}
                      >
                        Ejecutar demo
                      </Button>
                    </Stack>
                  </Box>
                );
              })}
            </Stack>

            <Alert severity="info" variant="outlined" sx={{ py: 0.75 }}>
              <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textPrimary }}>
                <strong>Limitaciones metodológicas:</strong> dominio exclusivo de 18 a 80 años
                (menores de edad y &gt; 80 bloqueados sin extrapolación), posible confusión
                terapéutica por estatinas en colesterol total y ausencia de validación externa en
                población colombiana. Uso exclusivamente académico.
              </Typography>
            </Alert>
          </>
        ) : (
          <>
            <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
              Casos sintéticos ilustrativos que utilizan <strong>exclusivamente reglas deterministas verificadas</strong>{' '}
              (sin ejecutar Machine Learning) para demostrar la clasificación automática por grupo
              poblacional y la transparencia cuando un parámetro no cuenta con rango verificado.
            </Typography>

            <Stack spacing={1.35}>
              {LAB_RULES_POPULATION_DEMO_PRESETS.map((preset) => {
                const isSelected = activePresetId === preset.id;
                return (
                  <Box
                    key={preset.id}
                    sx={{
                      p: 1.85,
                      borderRadius: '14px',
                      background: isSelected
                        ? 'linear-gradient(135deg, #D1FAE5 0%, #ECFDF5 100%)'
                        : '#FFFFFF',
                      border: `1px solid ${
                        isSelected ? DESIGN_TOKENS.colors.medicalTeal : 'rgba(13, 148, 136, 0.20)'
                      }`,
                      borderLeft: `4px solid ${
                        isSelected ? DESIGN_TOKENS.colors.emeraldDark : DESIGN_TOKENS.colors.emerald
                      }`,
                      boxShadow: isSelected
                        ? '0 8px 20px -12px rgba(13, 148, 136, 0.40)'
                        : '0 3px 10px -8px rgba(15, 39, 66, 0.14)',
                      transition: 'all 180ms ease',
                      '&:hover': {
                        borderColor: DESIGN_TOKENS.colors.medicalTeal,
                        transform: 'translateY(-1.5px)',
                      },
                    }}
                  >
                    <Stack
                      direction={{ xs: 'column', sm: 'row' }}
                      spacing={1.25}
                      sx={{ justifyContent: 'space-between', alignItems: { xs: 'stretch', sm: 'center' } }}
                    >
                      <Box>
                        <Stack direction="row" spacing={1} sx={{ alignItems: 'center', flexWrap: 'wrap', gap: 0.5 }}>
                          <Typography
                            variant="subtitle2"
                            sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}
                          >
                            {preset.title}
                          </Typography>
                          <Chip
                            size="small"
                            label={preset.populationTag}
                            sx={{
                              height: 22,
                              fontSize: '0.69rem',
                              bgcolor: DESIGN_TOKENS.colors.softMint,
                              color: DESIGN_TOKENS.colors.emeraldDark,
                              border: '1px solid rgba(16, 185, 129, 0.34)',
                            }}
                          />
                        </Stack>
                        <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                          {preset.subtitle}
                        </Typography>
                      </Box>
                      <Button
                        size="small"
                        variant={isSelected ? 'contained' : 'outlined'}
                        color="secondary"
                        startIcon={<PlayArrowRoundedIcon fontSize="small" />}
                        disabled={!isRulesAvailable || !onRunRulesPreset || isBusy}
                        onClick={() => onRunRulesPreset?.(preset)}
                        sx={{ flexShrink: 0 }}
                      >
                        Probar reglas
                      </Button>
                    </Stack>
                  </Box>
                );
              })}
            </Stack>
          </>
        )}
      </Stack>
    </Paper>
  );
}
