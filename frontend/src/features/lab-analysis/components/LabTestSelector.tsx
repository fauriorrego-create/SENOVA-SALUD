import {
  Box,
  Button,
  Card,
  CardActionArea,
  CardContent,
  Chip,
  Grid,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import BiotechOutlinedIcon from '@mui/icons-material/BiotechOutlined';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import CheckCircleRoundedIcon from '@mui/icons-material/CheckCircleRounded';
import BloodtypeOutlinedIcon from '@mui/icons-material/BloodtypeOutlined';
import ScienceOutlinedIcon from '@mui/icons-material/ScienceOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { EmptyState } from '../../../shared/components/EmptyState';
import { LoadingState } from '../../../shared/components/LoadingState';
import type { LabTestSummary } from '../types/lab.types';

interface LabTestSelectorProps {
  tests: LabTestSummary[];
  selectedTestId: number | null;
  loading: boolean;
  errorMessage: string | null;
  onSelectTest: (testId: number) => void;
  onRefresh: () => void;
}

export function LabTestSelector({
  tests,
  selectedTestId,
  loading,
  errorMessage,
  onSelectTest,
  onRefresh,
}: LabTestSelectorProps) {
  if (loading) {
    return (
      <LoadingState
        variant="skeleton"
        title="Consultando pruebas de laboratorio admitidas"
      />
    );
  }

  if (tests.length === 0) {
    return (
      <EmptyState
        icon={<BiotechOutlinedIcon />}
        title="Catálogo de pruebas de laboratorio pendiente de habilitación"
        description={
          errorMessage ||
          'Las pruebas de laboratorio, sus parámetros y los intervalos de referencia verificados se mostrarán automáticamente cuando el catálogo clínico esté publicado en el servidor.'
        }
        action={
          <Button
            variant="outlined"
            color="secondary"
            startIcon={<RefreshRoundedIcon />}
            onClick={onRefresh}
          >
            Verificar catálogo
          </Button>
        }
      />
    );
  }

  return (
    <Paper
      variant="outlined"
      sx={{
        overflow: 'hidden',
        background: DESIGN_TOKENS.gradients.cardTealSurface,
        borderColor: 'rgba(13, 148, 136, 0.24)',
        boxShadow: DESIGN_TOKENS.shadows.card,
      }}
    >
      <Box
        sx={{
          px: 3,
          py: 1.85,
          background: 'linear-gradient(135deg, #0F2742 0%, #0F4052 60%, #0D625A 100%)',
          color: '#FFFFFF',
          borderBottom: '3px solid #10B981',
        }}
      >
        <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 1 }}>
          <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 32,
                height: 32,
                borderRadius: '10px',
                display: 'grid',
                placeItems: 'center',
                bgcolor: 'rgba(16, 185, 129, 0.22)',
                border: '1px solid rgba(209, 250, 229, 0.36)',
                color: DESIGN_TOKENS.colors.softMint,
              }}
            >
              <BiotechOutlinedIcon fontSize="small" />
            </Box>
            <Typography variant="h6" component="h2" sx={{ color: '#FFFFFF', fontSize: '1.08rem' }}>
              1. Seleccione la prueba de laboratorio
            </Typography>
          </Stack>
          <Chip
            label={`${tests.length} ${tests.length === 1 ? 'prueba disponible' : 'pruebas disponibles'}`}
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

      <Box sx={{ p: { xs: 2.25, sm: 3 } }}>
        <Grid container spacing={2.25}>
          {tests.map((test) => {
            const isSelected = selectedTestId === test.id;
            const isHema = test.name.toLowerCase().includes('hemograma');
            return (
              <Grid key={test.id} size={{ xs: 12, sm: 6 }}>
                <Card
                  sx={{
                    height: '100%',
                    borderWidth: isSelected ? 2 : 1,
                    borderColor: isSelected
                      ? DESIGN_TOKENS.colors.medicalTeal
                      : 'rgba(15, 39, 66, 0.14)',
                    background: isSelected
                      ? 'linear-gradient(145deg, #E2FAF0 0%, #EFFDF8 55%, #FFFFFF 100%)'
                      : 'linear-gradient(145deg, #FFFFFF 0%, #F4F8FC 100%)',
                    boxShadow: isSelected
                      ? '0 12px 26px -14px rgba(13, 148, 136, 0.45)'
                      : '0 2px 8px -4px rgba(15, 39, 66, 0.08)',
                    position: 'relative',
                    overflow: 'hidden',
                    '&::before': {
                      content: '""',
                      display: 'block',
                      height: 4,
                      background: isSelected
                        ? 'linear-gradient(90deg, #0D9488 0%, #10B981 100%)'
                        : isHema
                          ? 'linear-gradient(90deg, #2563EB 0%, #38BDF8 100%)'
                          : 'linear-gradient(90deg, #0F2742 0%, #0D9488 100%)',
                    },
                    '&:hover': {
                      borderColor: DESIGN_TOKENS.colors.medicalTeal,
                      transform: 'translateY(-3px)',
                      boxShadow: DESIGN_TOKENS.shadows.cardHover,
                    },
                  }}
                >
                  <CardActionArea
                    onClick={() => onSelectTest(test.id)}
                    aria-pressed={isSelected}
                    sx={{ height: '100%', alignItems: 'flex-start', p: 0 }}
                  >
                    <CardContent sx={{ p: 2.25 }}>
                      <Stack spacing={1.25}>
                        <Stack direction="row" sx={{ justifyContent: 'space-between', alignItems: 'flex-start', gap: 1 }}>
                          <Box
                            sx={{
                              width: 36,
                              height: 36,
                              borderRadius: '10px',
                              display: 'grid',
                              placeItems: 'center',
                              background: isSelected
                                ? 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)'
                                : isHema
                                  ? 'linear-gradient(135deg, #2563EB 0%, #38BDF8 100%)'
                                  : 'linear-gradient(135deg, #0F2742 0%, #0D9488 100%)',
                              color: '#FFFFFF',
                              flexShrink: 0,
                            }}
                          >
                            {isHema ? <BloodtypeOutlinedIcon fontSize="small" /> : <ScienceOutlinedIcon fontSize="small" />}
                          </Box>
                          {isSelected && (
                            <Chip
                              size="small"
                              icon={<CheckCircleRoundedIcon sx={{ fontSize: '0.95rem !important', color: '#FFFFFF !important' }} />}
                              label="Seleccionada"
                              sx={{
                                bgcolor: DESIGN_TOKENS.colors.medicalTeal,
                                color: '#FFFFFF',
                                fontSize: '0.70rem',
                                height: 24,
                              }}
                            />
                          )}
                        </Stack>

                        <Typography
                          variant="subtitle1"
                          sx={{ fontWeight: 700, color: DESIGN_TOKENS.colors.deepNavy, lineHeight: 1.3 }}
                        >
                          {test.name}
                        </Typography>
                        <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                          {test.description}
                        </Typography>
                      </Stack>
                    </CardContent>
                  </CardActionArea>
                </Card>
              </Grid>
            );
          })}
        </Grid>
      </Box>
    </Paper>
  );
}
