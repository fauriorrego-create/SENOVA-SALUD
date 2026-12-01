import {
  Box,
  Button,
  Card,
  CardActions,
  CardContent,
  Chip,
  Container,
  Grid,
  Stack,
  Typography,
} from '@mui/material';
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded';
import CheckCircleOutlineRoundedIcon from '@mui/icons-material/CheckCircleOutlineRounded';
import MonitorHeartOutlinedIcon from '@mui/icons-material/MonitorHeartOutlined';
import BiotechOutlinedIcon from '@mui/icons-material/BiotechOutlined';
import { Link as RouterLink } from 'react-router-dom';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { SectionHeader } from '../../../shared/components/SectionHeader';

function XrayModuleIllustration() {
  return (
    <Box
      sx={{
        height: 186,
        borderRadius: '16px',
        background:
          'radial-gradient(circle at 86% 18%, rgba(56, 189, 248, 0.34), transparent 46%), linear-gradient(135deg, #0F2742 0%, #1D4ED8 62%, #0284C7 100%)',
        p: 2,
        position: 'relative',
        overflow: 'hidden',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        border: '1px solid rgba(56, 189, 248, 0.30)',
      }}
    >
      <Box
        component="svg"
        viewBox="0 0 320 130"
        fill="none"
        aria-hidden="true"
        sx={{ width: '100%', maxWidth: 320, height: 'auto' }}
      >
        <rect x="20" y="10" width="128" height="110" rx="10" fill="#071324" stroke="#38BDF8" strokeOpacity="0.65" />
        <path d="M84 22V108" stroke="#475569" strokeWidth="4" strokeLinecap="round" />
        <path
          d="M76 32C60 35 46 52 44 74C42 94 52 104 66 102C74 100 78 92 78 82V32Z"
          fill="#38BDF8"
          fillOpacity="0.30"
          stroke="#38BDF8"
          strokeWidth="1.6"
        />
        <path
          d="M92 32C108 35 122 52 124 74C126 94 116 104 102 102C94 100 90 92 90 82V32Z"
          fill="#38BDF8"
          fillOpacity="0.30"
          stroke="#38BDF8"
          strokeWidth="1.6"
        />
        <line x1="28" y1="66" x2="140" y2="66" stroke="#10B981" strokeWidth="1.8" strokeDasharray="4 4" />
        <rect x="168" y="16" width="132" height="22" rx="6" fill="rgba(255,255,255,0.12)" />
        <rect x="178" y="24" width="88" height="6" rx="3" fill="#38BDF8" />
        <rect x="168" y="45" width="132" height="22" rx="6" fill="rgba(255,255,255,0.12)" />
        <rect x="178" y="53" width="68" height="6" rx="3" fill="#93C5FD" />
        <rect x="168" y="74" width="132" height="22" rx="6" fill="rgba(255,255,255,0.12)" />
        <rect x="178" y="82" width="54" height="6" rx="3" fill="#10B981" />
        <rect x="168" y="103" width="132" height="16" rx="5" fill="rgba(56,189,248,0.22)" />
      </Box>
      <Typography
        variant="caption"
        sx={{
          position: 'absolute',
          right: 12,
          bottom: 8,
          color: 'rgba(241, 245, 249, 0.78)',
          fontSize: '0.67rem',
        }}
      >
        Representación conceptual
      </Typography>
    </Box>
  );
}

function LabModuleIllustration() {
  return (
    <Box
      sx={{
        height: 186,
        borderRadius: '16px',
        background:
          'radial-gradient(circle at 18% 18%, rgba(209, 250, 229, 0.22), transparent 46%), linear-gradient(135deg, #0F2742 0%, #0D9488 58%, #10B981 100%)',
        p: 2,
        position: 'relative',
        overflow: 'hidden',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        border: '1px solid rgba(209, 250, 229, 0.34)',
      }}
    >
      <Box
        component="svg"
        viewBox="0 0 320 130"
        fill="none"
        aria-hidden="true"
        sx={{ width: '100%', maxWidth: 320, height: 'auto' }}
      >
        <rect x="20" y="14" width="280" height="102" rx="10" fill="#071B26" stroke="#D1FAE5" strokeOpacity="0.52" />
        {[34, 62, 90].map((y, idx) => (
          <g key={y}>
            <rect x="36" y={y} width="76" height="8" rx="4" fill="#CBD5E1" fillOpacity="0.65" />
            <rect x="128" y={y} width="152" height="8" rx="4" fill="#1E293B" />
            <rect x="160" y={y} width="78" height="8" rx="4" fill="#10B981" fillOpacity="0.52" />
            <circle
              cx={idx === 0 ? 196 : idx === 1 ? 180 : 250}
              cy={y + 4}
              r="6.5"
              fill={idx === 2 ? '#38BDF8' : '#10B981'}
            />
          </g>
        ))}
      </Box>
      <Typography
        variant="caption"
        sx={{
          position: 'absolute',
          right: 12,
          bottom: 8,
          color: 'rgba(241, 245, 249, 0.78)',
          fontSize: '0.67rem',
        }}
      >
        Representación conceptual
      </Typography>
    </Box>
  );
}

export function ModulesShowcaseSection() {
  const modules = [
    {
      badge: 'Módulo 01 · Imagenología',
      title: 'Análisis de radiografías (rayos X)',
      description:
        'Carga, validación binaria sin metadatos EXIF, visor radiológico interactivo e inferencia Deep Learning para adultos y adultos mayores, con control explícito de alcance pediátrico y neonatal.',
      icon: <MonitorHeartOutlinedIcon sx={{ color: '#FFFFFF', fontSize: 20 }} />,
      iconGradient: 'linear-gradient(135deg, #2563EB 0%, #38BDF8 100%)',
      accentColor: DESIGN_TOKENS.colors.primaryBlue,
      chipBg: DESIGN_TOKENS.colors.skyBlueSoft,
      cardBg: DESIGN_TOKENS.gradients.cardBlueSurface,
      cardBorder: 'rgba(37, 99, 235, 0.22)',
      highlightBg: 'rgba(37, 99, 235, 0.06)',
      topStripe: 'linear-gradient(90deg, #0F2742 0%, #2563EB 55%, #38BDF8 100%)',
      buttonColor: 'primary' as const,
      ctaLabel: 'Abrir módulo de radiografías',
      to: '/xray-analysis',
      illustration: <XrayModuleIllustration />,
      highlights: [
        'DenseNet-121 preentrenado (TorchXRayVision) en 4 hallazgos exactos',
        'Visor clínico con zoom, desplazamiento, ajuste y pantalla ampliada',
        'Diferenciación entre radiografías adultas, pediátricas y neonatales',
        'Puntuaciones numéricas diferenciadas de probabilidades clínicas',
      ],
    },
    {
      badge: 'Módulo 02 · Datos clínicos',
      title: 'Análisis de resultados de laboratorio',
      description:
        'Ingreso de edad en días, meses o años con detección automática del grupo poblacional y comparación frente a intervalos verificados, más demostración académica controlada de Machine Learning.',
      icon: <BiotechOutlinedIcon sx={{ color: '#FFFFFF', fontSize: 20 }} />,
      iconGradient: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
      accentColor: DESIGN_TOKENS.colors.medicalTeal,
      chipBg: DESIGN_TOKENS.colors.softMint,
      cardBg: DESIGN_TOKENS.gradients.cardTealSurface,
      cardBorder: 'rgba(13, 148, 136, 0.24)',
      highlightBg: 'rgba(16, 185, 129, 0.07)',
      topStripe: 'linear-gradient(90deg, #0F2742 0%, #0D9488 55%, #10B981 100%)',
      buttonColor: 'secondary' as const,
      ctaLabel: 'Abrir módulo de laboratorio',
      to: '/lab-analysis',
      illustration: <LabModuleIllustration />,
      highlights: [
        'Cobertura de 5 grupos: recién nacidos, niños, adolescentes, adultos y mayores',
        'Rangos verificados diferenciados por edad, sexo y ayuno (NIH / ADA / NHLBI)',
        'Transparencia total cuando no existe rango verificado para un parámetro',
        'Demo ML NHANES estrictamente limitada a 18–80 años sin extrapolación',
      ],
    },
  ];

  return (
    <Box
      id="modulos-principales"
      component="section"
      sx={{
        scrollMarginTop: 'var(--sanova-navbar-height, 76px)',
        position: 'relative',
        overflow: 'hidden',
        pt: { xs: 6, md: 8.5 },
        pb: { xs: 10, md: 12.5 },
        background: DESIGN_TOKENS.gradients.canvasBlueWash,
      }}
    >
      {/* Subtle geometric background rings */}
      <Box
        aria-hidden="true"
        sx={{
          position: 'absolute',
          top: -80,
          right: -120,
          width: 360,
          height: 360,
          borderRadius: '50%',
          border: '1px solid rgba(37, 99, 235, 0.12)',
          pointerEvents: 'none',
        }}
      />

      <Container maxWidth="xl" sx={{ position: 'relative', zIndex: 1 }}>
        <Stack spacing={5}>
          <SectionHeader
            eyebrow="Funcionalidades principales"
            title="Dos módulos especializados para apoyar el análisis clínico"
            subtitle="Sanova concentra su alcance exclusivamente en el análisis orientativo de radiografías y resultados de laboratorio, combinando rigor clínico, claridad visual y trazabilidad."
            tone="blue"
          />

          <Grid container spacing={3.5}>
            {modules.map((mod, idx) => (
              <Grid
                key={mod.to}
                size={{ xs: 12, md: 6 }}
                className={idx === 0 ? 'sanova-stagger-1' : 'sanova-stagger-2'}
              >
                <Card
                  sx={{
                    height: '100%',
                    display: 'flex',
                    flexDirection: 'column',
                    position: 'relative',
                    overflow: 'hidden',
                    background: mod.cardBg,
                    borderColor: mod.cardBorder,
                    boxShadow: DESIGN_TOKENS.shadows.card,
                    '&::before': {
                      content: '""',
                      display: 'block',
                      height: 5,
                      background: mod.topStripe,
                    },
                    '&:hover': {
                      borderColor: mod.accentColor,
                      boxShadow: DESIGN_TOKENS.shadows.cardHover,
                      transform: 'translateY(-6px)',
                    },
                  }}
                >
                  <CardContent sx={{ flexGrow: 1, p: { xs: 2.5, sm: 3.25 } }}>
                    <Stack spacing={2.5}>
                      {mod.illustration}

                      <Stack
                        direction="row"
                        sx={{ alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 1 }}
                      >
                        <Chip
                          label={mod.badge}
                          size="small"
                          sx={{
                            bgcolor: mod.chipBg,
                            color: mod.accentColor,
                            border: `1px solid ${mod.cardBorder}`,
                            fontWeight: 700,
                          }}
                        />
                        <Box
                          sx={{
                            width: 40,
                            height: 40,
                            borderRadius: '12px',
                            display: 'grid',
                            placeItems: 'center',
                            background: mod.iconGradient,
                            boxShadow: '0 8px 18px -8px rgba(15, 39, 66, 0.35)',
                          }}
                        >
                          {mod.icon}
                        </Box>
                      </Stack>

                      <Box>
                        <Typography
                          variant="h5"
                          component="h3"
                          sx={{ color: DESIGN_TOKENS.colors.deepNavy, mb: 1 }}
                        >
                          {mod.title}
                        </Typography>
                        <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                          {mod.description}
                        </Typography>
                      </Box>

                      <Box
                        sx={{
                          p: 2,
                          borderRadius: '14px',
                          bgcolor: mod.highlightBg,
                          border: `1px solid ${mod.cardBorder}`,
                        }}
                      >
                        <Stack spacing={1.15}>
                          {mod.highlights.map((point) => (
                            <Stack
                              key={point}
                              direction="row"
                              spacing={1.25}
                              sx={{ alignItems: 'flex-start' }}
                            >
                              <CheckCircleOutlineRoundedIcon
                                sx={{
                                  fontSize: 18,
                                  color: mod.accentColor,
                                  mt: 0.25,
                                  flexShrink: 0,
                                }}
                              />
                              <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 500 }}>
                                {point}
                              </Typography>
                            </Stack>
                          ))}
                        </Stack>
                      </Box>
                    </Stack>
                  </CardContent>

                  <CardActions sx={{ px: { xs: 2.5, sm: 3.25 }, pb: 3.25, pt: 0 }}>
                    <Button
                      component={RouterLink}
                      to={mod.to}
                      variant="contained"
                      color={mod.buttonColor}
                      fullWidth
                      size="large"
                      endIcon={<ArrowForwardRoundedIcon />}
                      sx={{ py: 1.4 }}
                    >
                      {mod.ctaLabel}
                    </Button>
                  </CardActions>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Stack>
      </Container>

      {/* Smooth wave into dark institutional HowItWorks section */}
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
          d="M0 38 C 420 0, 1020 74, 1440 24 L 1440 64 L 0 64 Z"
          fill="#0F2742"
        />
      </Box>
    </Box>
  );
}
