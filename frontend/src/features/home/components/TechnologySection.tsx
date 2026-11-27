import { Box, Card, CardContent, Container, Grid, Stack, Typography } from '@mui/material';
import AutoAwesomeOutlinedIcon from '@mui/icons-material/AutoAwesomeOutlined';
import HubOutlinedIcon from '@mui/icons-material/HubOutlined';
import LayersOutlinedIcon from '@mui/icons-material/LayersOutlined';
import CenterFocusStrongOutlinedIcon from '@mui/icons-material/CenterFocusStrongOutlined';
import DataObjectOutlinedIcon from '@mui/icons-material/DataObjectOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { SectionHeader } from '../../../shared/components/SectionHeader';

const TECHNOLOGIES = [
  {
    title: 'Deep Learning radiográfico',
    description:
      'PyTorch y Torchvision ejecutan el modelo preentrenado TorchXRayVision DenseNet-121 (Apache-2.0, weights_only=True) verificado por SHA-256 sobre 4 hallazgos torácicos autorizados.',
    icon: <LayersOutlinedIcon />,
    accent: DESIGN_TOKENS.colors.primaryBlue,
    iconBg: 'linear-gradient(135deg, #2563EB 0%, #38BDF8 100%)',
    surface: 'linear-gradient(160deg, #FFFFFF 0%, #EDF5FF 100%)',
    border: 'rgba(37, 99, 235, 0.22)',
  },
  {
    title: 'Visión artificial segura',
    description:
      'OpenCV y Pillow validan firmas binarias, dimensiones e integridad, eliminan metadatos EXIF y normalizan cada radiografía estrictamente en memoria.',
    icon: <CenterFocusStrongOutlinedIcon />,
    accent: '#0284C7',
    iconBg: 'linear-gradient(135deg, #0284C7 0%, #38BDF8 100%)',
    surface: 'linear-gradient(160deg, #FFFFFF 0%, #E8F7FE 100%)',
    border: 'rgba(56, 189, 248, 0.30)',
  },
  {
    title: 'Reglas clínicas verificadas',
    description:
      'Motor determinista conectado a intervalos de referencia y límites de decisión clínica de MedlinePlus (NIH), ADA y NHLBI diferenciados para 5 grupos poblacionales.',
    icon: <AutoAwesomeOutlinedIcon />,
    accent: DESIGN_TOKENS.colors.medicalTeal,
    iconBg: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
    surface: 'linear-gradient(160deg, #FFFFFF 0%, #EBFBF5 100%)',
    border: 'rgba(13, 148, 136, 0.24)',
  },
  {
    title: 'Machine Learning controlado',
    description:
      'Scikit-learn y Joblib respaldan la demostración académica experimental entrenada en CDC NHANES 2021–2023, estrictamente acotada a 18–80 años sin extrapolaciones.',
    icon: <HubOutlinedIcon />,
    accent: DESIGN_TOKENS.colors.emeraldDark,
    iconBg: 'linear-gradient(135deg, #059669 0%, #10B981 100%)',
    surface: 'linear-gradient(160deg, #FFFFFF 0%, #E6FAF2 100%)',
    border: 'rgba(16, 185, 129, 0.26)',
  },
  {
    title: 'API REST y persistencia técnica',
    description:
      'FastAPI, Pydantic, SQLAlchemy y PostgreSQL en Supabase (TLS y RLS) gestionan catálogos, referencias, metadatos de modelos y eventos no identificables.',
    icon: <DataObjectOutlinedIcon />,
    accent: DESIGN_TOKENS.colors.deepNavy,
    iconBg: 'linear-gradient(135deg, #0F2742 0%, #2563EB 100%)',
    surface: 'linear-gradient(160deg, #FFFFFF 0%, #ECF2FA 100%)',
    border: 'rgba(15, 39, 66, 0.20)',
  },
] as const;

export function TechnologySection() {
  return (
    <Box
      component="section"
      sx={{
        py: { xs: 7, md: 9.5 },
        background: DESIGN_TOKENS.gradients.canvasTechWash,
        position: 'relative',
      }}
    >
      <Container maxWidth="xl">
        <Stack spacing={5}>
          <SectionHeader
            eyebrow="Tecnología aplicada"
            title="Fundamentos científicos y tecnológicos que impulsan Sanova"
            subtitle="Cada componente tecnológico tiene una responsabilidad delimitada, verificada y documentada sin cajas negras ni simulaciones."
            tone="blue"
          />

          <Grid container spacing={2.75}>
            {TECHNOLOGIES.map((tech, index) => (
              <Grid
                key={tech.title}
                size={{ xs: 12, sm: 6, lg: index < 3 ? 4 : 6 }}
              >
                <Card
                  sx={{
                    height: '100%',
                    background: tech.surface,
                    borderColor: tech.border,
                    position: 'relative',
                    overflow: 'hidden',
                    '&::before': {
                      content: '""',
                      display: 'block',
                      height: 4,
                      background: tech.iconBg,
                    },
                    '&:hover': {
                      borderColor: tech.accent,
                      boxShadow: DESIGN_TOKENS.shadows.cardHover,
                      transform: 'translateY(-4px)',
                    },
                  }}
                >
                  <CardContent sx={{ p: 3.25 }}>
                    <Stack spacing={2}>
                      <Box
                        sx={{
                          width: 48,
                          height: 48,
                          borderRadius: '14px',
                          display: 'grid',
                          placeItems: 'center',
                          background: tech.iconBg,
                          color: '#FFFFFF',
                          boxShadow: '0 8px 18px -8px rgba(15, 39, 66, 0.34)',
                        }}
                      >
                        {tech.icon}
                      </Box>
                      <Typography variant="h6" component="h3" sx={{ color: DESIGN_TOKENS.colors.deepNavy }}>
                        {tech.title}
                      </Typography>
                      <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                        {tech.description}
                      </Typography>
                    </Stack>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Stack>
      </Container>
    </Box>
  );
}
