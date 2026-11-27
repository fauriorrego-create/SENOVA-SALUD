import { Box, Button, Chip, Container, Grid, Stack, Typography } from '@mui/material';
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded';
import MonitorHeartOutlinedIcon from '@mui/icons-material/MonitorHeartOutlined';
import BiotechOutlinedIcon from '@mui/icons-material/BiotechOutlined';
import VerifiedUserOutlinedIcon from '@mui/icons-material/VerifiedUserOutlined';
import LockClockOutlinedIcon from '@mui/icons-material/LockClockOutlined';
import PublicOutlinedIcon from '@mui/icons-material/PublicOutlined';
import GroupsOutlinedIcon from '@mui/icons-material/GroupsOutlined';
import { Link as RouterLink } from 'react-router-dom';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { HeroMedicalVisual } from './HeroMedicalVisual';

const POPULATION_CHIPS = [
  'Recién nacidos',
  'Niños',
  'Adolescentes',
  'Adultos',
  'Adultos mayores',
] as const;

export function HeroSection() {
  return (
    <Box
      component="section"
      sx={{
        position: 'relative',
        overflow: 'hidden',
        bgcolor: DESIGN_TOKENS.colors.deepNavy,
        color: '#FFFFFF',
        pt: { xs: 6, sm: 8, md: 9.5 },
        pb: { xs: 10, sm: 12, md: 13.5 },
        backgroundImage: DESIGN_TOKENS.gradients.hero,
      }}
    >
      {/* Subtle architectural tech grid */}
      <Box
        aria-hidden="true"
        sx={{
          position: 'absolute',
          inset: 0,
          opacity: 0.16,
          backgroundImage:
            'linear-gradient(rgba(56, 189, 248, 0.24) 1px, transparent 1px), linear-gradient(90deg, rgba(16, 185, 129, 0.22) 1px, transparent 1px)',
          backgroundSize: '42px 42px',
          maskImage: 'radial-gradient(ellipse at center, black 46%, transparent 86%)',
          pointerEvents: 'none',
        }}
      />

      {/* Ambient decorative medical orbs */}
      <Box
        aria-hidden="true"
        sx={{
          position: 'absolute',
          top: -90,
          right: '8%',
          width: 340,
          height: 340,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(56, 189, 248, 0.24) 0%, transparent 68%)',
          filter: 'blur(20px)',
          pointerEvents: 'none',
        }}
      />
      <Box
        aria-hidden="true"
        sx={{
          position: 'absolute',
          bottom: 20,
          left: '-6%',
          width: 320,
          height: 320,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(16, 185, 129, 0.24) 0%, transparent 70%)',
          filter: 'blur(24px)',
          pointerEvents: 'none',
        }}
      />

      {/* Subtle ECG clinical wave trace */}
      <Box
        component="svg"
        viewBox="0 0 1200 120"
        fill="none"
        aria-hidden="true"
        sx={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 58,
          width: '100%',
          height: 76,
          opacity: 0.14,
          pointerEvents: 'none',
        }}
      >
        <path
          d="M0 70 H260 L290 70 L306 24 L324 102 L342 46 L356 70 H720 L748 70 L764 28 L782 98 L798 50 L812 70 H1200"
          stroke="url(#heroEcgStroke)"
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <defs>
          <linearGradient id="heroEcgStroke" x1="0" y1="0" x2="1200" y2="0" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#38BDF8" stopOpacity="0" />
            <stop offset="30%" stopColor="#38BDF8" />
            <stop offset="70%" stopColor="#10B981" />
            <stop offset="100%" stopColor="#10B981" stopOpacity="0" />
          </linearGradient>
        </defs>
      </Box>

      <Container maxWidth="xl" sx={{ position: 'relative', zIndex: 1 }}>
        <Grid container spacing={{ xs: 4.5, lg: 6 }} sx={{ alignItems: 'center' }}>
          <Grid size={{ xs: 12, lg: 6 }}>
            <Stack spacing={3} className="sanova-fade-in">
              <Chip
                label="Plataforma académica de inteligencia artificial en salud"
                size="small"
                sx={{
                  alignSelf: 'flex-start',
                  height: 'auto',
                  '& .MuiChip-label': { whiteSpace: 'normal', py: 0.5 },
                  bgcolor: 'rgba(16, 185, 129, 0.18)',
                  color: DESIGN_TOKENS.colors.softMint,
                  border: '1px solid rgba(16, 185, 129, 0.44)',
                  boxShadow: '0 0 22px rgba(16, 185, 129, 0.18)',
                  fontWeight: 700,
                  px: 1.4,
                }}
              />

              <Typography
                variant="h1"
                component="h1"
                sx={{
                  fontSize: { xs: '2.25rem', sm: '2.95rem', md: '3.55rem' },
                  color: '#FFFFFF',
                }}
              >
                Inteligencia artificial{' '}
                <Box
                  component="span"
                  sx={{
                    background: DESIGN_TOKENS.gradients.accentText,
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                  }}
                >
                  al servicio de la salud.
                </Box>
              </Typography>

              <Typography
                variant="subtitle1"
                sx={{
                  color: 'rgba(241, 245, 249, 0.90)',
                  fontSize: { xs: '1.02rem', md: '1.14rem' },
                  maxWidth: 600,
                }}
              >
                Sanova apoya el análisis orientativo de radiografías de tórax y resultados de
                laboratorio integrando Deep Learning, visión artificial, referencias clínicas
                diferenciadas por edad y Machine Learning controlado.
              </Typography>

              <Box
                sx={{
                  p: 1.75,
                  borderRadius: '16px',
                  bgcolor: 'rgba(255, 255, 255, 0.05)',
                  border: '1px solid rgba(56, 189, 248, 0.22)',
                  backdropFilter: 'blur(8px)',
                }}
              >
                <Stack spacing={1.1}>
                  <Stack direction="row" spacing={0.85} sx={{ alignItems: 'center' }}>
                    <GroupsOutlinedIcon sx={{ fontSize: 18, color: DESIGN_TOKENS.colors.skyBlue }} />
                    <Typography
                      variant="caption"
                      sx={{
                        color: '#BAE6FD',
                        fontWeight: 700,
                        letterSpacing: '0.05em',
                        textTransform: 'uppercase',
                      }}
                    >
                      Cobertura poblacional estructurada
                    </Typography>
                  </Stack>
                  <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 0.85 }}>
                    {POPULATION_CHIPS.map((group) => (
                      <Chip
                        key={group}
                        label={group}
                        size="small"
                        sx={{
                          bgcolor: 'rgba(15, 39, 66, 0.65)',
                          color: '#F8FAFC',
                          border: '1px solid rgba(56, 189, 248, 0.34)',
                          fontSize: '0.76rem',
                          '&:hover': {
                            bgcolor: 'rgba(56, 189, 248, 0.22)',
                            borderColor: DESIGN_TOKENS.colors.skyBlue,
                          },
                        }}
                      />
                    ))}
                  </Stack>
                </Stack>
              </Box>

              <Stack
                direction={{ xs: 'column', sm: 'row' }}
                spacing={2}
                sx={{ pt: 0.5, alignItems: { xs: 'stretch', sm: 'center' } }}
              >
                <Button
                  component={RouterLink}
                  to="/xray-analysis"
                  variant="contained"
                  color="primary"
                  size="large"
                  startIcon={<MonitorHeartOutlinedIcon />}
                  endIcon={<ArrowForwardRoundedIcon />}
                  sx={{
                    py: 1.55,
                    px: 3.25,
                    boxShadow: DESIGN_TOKENS.shadows.glowBlue,
                  }}
                >
                  Analizar radiografía
                </Button>
                <Button
                  component={RouterLink}
                  to="/lab-analysis"
                  variant="contained"
                  color="secondary"
                  size="large"
                  startIcon={<BiotechOutlinedIcon />}
                  endIcon={<ArrowForwardRoundedIcon />}
                  sx={{
                    py: 1.55,
                    px: 3.25,
                    boxShadow: DESIGN_TOKENS.shadows.glowTeal,
                  }}
                >
                  Analizar resultados de laboratorio
                </Button>
              </Stack>

              <Stack
                direction={{ xs: 'column', sm: 'row' }}
                spacing={{ xs: 1.25, sm: 2.5 }}
                sx={{
                  pt: 2,
                  borderTop: '1px solid rgba(56, 189, 248, 0.22)',
                }}
              >
                {[
                  {
                    icon: <LockClockOutlinedIcon sx={{ fontSize: 18, color: DESIGN_TOKENS.colors.emerald }} />,
                    text: 'Procesamiento temporal',
                  },
                  {
                    icon: <VerifiedUserOutlinedIcon sx={{ fontSize: 18, color: DESIGN_TOKENS.colors.skyBlue }} />,
                    text: 'Resultados orientativos',
                  },
                  {
                    icon: <PublicOutlinedIcon sx={{ fontSize: 18, color: DESIGN_TOKENS.colors.emerald }} />,
                    text: 'Acceso libre sin registro',
                  },
                ].map((item) => (
                  <Stack key={item.text} direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                    <Box
                      sx={{
                        width: 28,
                        height: 28,
                        borderRadius: '8px',
                        display: 'grid',
                        placeItems: 'center',
                        bgcolor: 'rgba(255, 255, 255, 0.07)',
                        border: '1px solid rgba(255, 255, 255, 0.12)',
                      }}
                    >
                      {item.icon}
                    </Box>
                    <Typography variant="body2" sx={{ color: 'rgba(241, 245, 249, 0.90)', fontWeight: 500 }}>
                      {item.text}
                    </Typography>
                  </Stack>
                ))}
              </Stack>
            </Stack>
          </Grid>

          <Grid size={{ xs: 12, lg: 6 }}>
            <HeroMedicalVisual />
          </Grid>
        </Grid>
      </Container>

      {/* Smooth organic curve transition into Section 2 */}
      <Box
        component="svg"
        viewBox="0 0 1440 72"
        preserveAspectRatio="none"
        aria-hidden="true"
        sx={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: -1,
          width: '100%',
          height: { xs: 36, md: 58 },
          display: 'block',
          pointerEvents: 'none',
        }}
      >
        <path
          d="M0 32 C 360 76, 1080 -8, 1440 40 L 1440 72 L 0 72 Z"
          fill="#E7F0FD"
        />
      </Box>
    </Box>
  );
}
