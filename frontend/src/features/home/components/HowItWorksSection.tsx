import { Box, Container, Grid, Paper, Stack, Typography } from '@mui/material';
import CloudUploadOutlinedIcon from '@mui/icons-material/CloudUploadOutlined';
import FactCheckOutlinedIcon from '@mui/icons-material/FactCheckOutlined';
import PsychologyOutlinedIcon from '@mui/icons-material/PsychologyOutlined';
import AssessmentOutlinedIcon from '@mui/icons-material/AssessmentOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { SectionHeader } from '../../../shared/components/SectionHeader';

const WORKFLOW_STEPS = [
  {
    step: '01',
    title: 'Ingreso e identificación etaria',
    description:
      'Cargue una radiografía o seleccione un examen de laboratorio indicando la edad en días, meses o años para determinar automáticamente el grupo poblacional.',
    icon: <CloudUploadOutlinedIcon />,
    accent: DESIGN_TOKENS.colors.skyBlue,
    gradient: 'linear-gradient(135deg, #2563EB 0%, #38BDF8 100%)',
    borderGlow: 'rgba(56, 189, 248, 0.36)',
  },
  {
    step: '02',
    title: 'Validación y preparación',
    description:
      'Se verifican formato, integridad binaria, eliminación de metadatos EXIF o coherencia de unidades y referencias antes del procesamiento.',
    icon: <FactCheckOutlinedIcon />,
    accent: '#38BDF8',
    gradient: 'linear-gradient(135deg, #0284C7 0%, #38BDF8 100%)',
    borderGlow: 'rgba(56, 189, 248, 0.42)',
  },
  {
    step: '03',
    title: 'Análisis controlado en servidor',
    description:
      'El backend ejecuta el método autorizado según la población: DenseNet-121 para tórax adulto, reglas verificadas para laboratorio y demo ML controlada en 18–80 años.',
    icon: <PsychologyOutlinedIcon />,
    accent: DESIGN_TOKENS.colors.medicalTeal,
    gradient: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
    borderGlow: 'rgba(13, 148, 136, 0.44)',
  },
  {
    step: '04',
    title: 'Visualización orientativa y limpieza',
    description:
      'Presentación visual clara mediante barras, tarjetas, fuentes verificadas y limitaciones médicas, eliminando los datos temporales sin almacenamiento personal.',
    icon: <AssessmentOutlinedIcon />,
    accent: DESIGN_TOKENS.colors.emerald,
    gradient: 'linear-gradient(135deg, #10B981 0%, #34D399 100%)',
    borderGlow: 'rgba(16, 185, 129, 0.44)',
  },
] as const;

export function HowItWorksSection() {
  return (
    <Box
      component="section"
      sx={{
        position: 'relative',
        overflow: 'hidden',
        pt: { xs: 7, md: 9.5 },
        pb: { xs: 10.5, md: 13 },
        bgcolor: DESIGN_TOKENS.colors.deepNavy,
        backgroundImage: DESIGN_TOKENS.gradients.darkSection,
        color: '#FFFFFF',
      }}
    >
      {/* Subtle diagnostic dot grid */}
      <Box
        aria-hidden="true"
        sx={{
          position: 'absolute',
          inset: 0,
          opacity: 0.16,
          backgroundImage: 'radial-gradient(rgba(56, 189, 248, 0.45) 1px, transparent 1px)',
          backgroundSize: '28px 28px',
          pointerEvents: 'none',
        }}
      />

      <Container maxWidth="xl" sx={{ position: 'relative', zIndex: 1 }}>
        <Stack spacing={6}>
          <SectionHeader
            eyebrow="Flujo de trabajo"
            title="Cómo funciona Sanova"
            subtitle="Un proceso transparente de cuatro etapas diseñado para validar cada entrada, respetar las fronteras poblacionales de cada modelo y mostrar resultados comprensibles."
            align="center"
            light
          />

          <Box sx={{ position: 'relative' }}>
            {/* Luminous horizontal timeline connector on desktop */}
            <Box
              aria-hidden="true"
              sx={{
                display: { xs: 'none', lg: 'block' },
                position: 'absolute',
                top: 46,
                left: '10%',
                right: '10%',
                height: 2,
                background: 'linear-gradient(90deg, #2563EB 0%, #38BDF8 36%, #0D9488 70%, #10B981 100%)',
                opacity: 0.45,
                pointerEvents: 'none',
              }}
            />

            <Grid container spacing={3}>
              {WORKFLOW_STEPS.map((item, idx) => (
                <Grid
                  key={item.step}
                  size={{ xs: 12, sm: 6, lg: 3 }}
                  className={`sanova-stagger-${idx + 1}`}
                >
                  <Paper
                    variant="outlined"
                    sx={{
                      height: '100%',
                      p: 3.25,
                      background:
                        'linear-gradient(160deg, rgba(255, 255, 255, 0.08) 0%, rgba(15, 39, 66, 0.55) 100%)',
                      backdropFilter: 'blur(12px)',
                      borderColor: 'rgba(56, 189, 248, 0.22)',
                      color: '#FFFFFF',
                      position: 'relative',
                      overflow: 'hidden',
                      boxShadow: '0 16px 36px -20px rgba(2, 10, 24, 0.65)',
                      transition: 'border-color 220ms ease, transform 220ms ease, box-shadow 220ms ease',
                      '&::after': {
                        content: '""',
                        position: 'absolute',
                        left: 0,
                        right: 0,
                        bottom: 0,
                        height: 3,
                        background: item.gradient,
                        opacity: 0.78,
                      },
                      '&:hover': {
                        borderColor: item.borderGlow,
                        transform: 'translateY(-5px)',
                        boxShadow: '0 22px 44px -18px rgba(2, 10, 24, 0.85)',
                      },
                    }}
                  >
                    <Stack spacing={2.25}>
                      <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
                        <Box
                          sx={{
                            width: 52,
                            height: 52,
                            borderRadius: '15px',
                            display: 'grid',
                            placeItems: 'center',
                            background: item.gradient,
                            color: '#FFFFFF',
                            boxShadow: '0 10px 22px -8px rgba(56, 189, 248, 0.45)',
                          }}
                        >
                          {item.icon}
                        </Box>
                        <Typography
                          variant="h4"
                          component="span"
                          sx={{
                            color: 'rgba(209, 250, 229, 0.26)',
                            fontWeight: 800,
                            lineHeight: 1,
                            letterSpacing: '-0.03em',
                          }}
                        >
                          {item.step}
                        </Typography>
                      </Stack>

                      <Typography variant="h6" component="h3" sx={{ color: '#FFFFFF' }}>
                        {item.title}
                      </Typography>

                      <Typography variant="body2" sx={{ color: 'rgba(226, 232, 240, 0.84)' }}>
                        {item.description}
                      </Typography>
                    </Stack>
                  </Paper>
                </Grid>
              ))}
            </Grid>
          </Box>
        </Stack>
      </Container>

      {/* Smooth wave transition into TechnologySection */}
      <Box
        component="svg"
        viewBox="0 0 1440 64"
        preserveAspectRatio="none"
        aria-hidden="true"
        sx={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: -1,
          width: '100%',
          height: { xs: 34, md: 54 },
          display: 'block',
          pointerEvents: 'none',
        }}
      >
        <path
          d="M0 20 C 420 68, 1040 0, 1440 42 L 1440 64 L 0 64 Z"
          fill="#EAF1FB"
        />
      </Box>
    </Box>
  );
}
