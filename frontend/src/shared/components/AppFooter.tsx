import { Box, Chip, Container, Divider, Grid, Link, Stack, Typography } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';
import ShieldOutlinedIcon from '@mui/icons-material/ShieldOutlined';
import LocalHospitalOutlinedIcon from '@mui/icons-material/LocalHospitalOutlined';
import GroupsOutlinedIcon from '@mui/icons-material/GroupsOutlined';
import ArrowForwardIosRoundedIcon from '@mui/icons-material/ArrowForwardIosRounded';
import ExploreOutlinedIcon from '@mui/icons-material/ExploreOutlined';
import { DESIGN_TOKENS } from '../../app/tokens';
import { SanovaLogo } from './SanovaLogo';

export function AppFooter() {
  return (
    <Box
      component="footer"
      sx={{
        bgcolor: DESIGN_TOKENS.colors.deepNavyDark,
        color: '#E2E8F0',
        pt: { xs: 6.5, md: 8 },
        pb: 4,
        mt: 'auto',
        position: 'relative',
        overflow: 'hidden',
        backgroundImage:
          'radial-gradient(circle at 88% 12%, rgba(16, 185, 129, 0.18), transparent 36%), radial-gradient(circle at 12% 88%, rgba(37, 99, 235, 0.20), transparent 38%), linear-gradient(160deg, #0F2742 0%, #091A2E 100%)',
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 4,
          background: DESIGN_TOKENS.gradients.spectrumLine,
        },
      }}
    >
      <Container maxWidth="xl" sx={{ position: 'relative', zIndex: 1 }}>
        <Grid container spacing={3.5}>
          <Grid size={{ xs: 12, md: 4 }}>
            <Stack spacing={2.25}>
              <SanovaLogo variant="light" showTagline size="lg" />
              <Typography variant="body2" sx={{ color: 'rgba(226, 232, 240, 0.84)', maxWidth: 360 }}>
                Prototipo académico web del sector salud para el apoyo orientativo al análisis de
                radiografías y resultados de laboratorio mediante Deep Learning, visión artificial,
                reglas clínicas verificadas y Machine Learning controlado.
              </Typography>
              <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 0.85 }}>
                <Chip
                  size="small"
                  icon={<GroupsOutlinedIcon sx={{ fontSize: '0.95rem !important', color: '#D1FAE5 !important' }} />}
                  label="5 grupos poblacionales"
                  sx={{
                    bgcolor: 'rgba(16, 185, 129, 0.18)',
                    color: '#D1FAE5',
                    border: '1px solid rgba(16, 185, 129, 0.36)',
                  }}
                />
                <Chip
                  size="small"
                  label="Sin cuentas ni almacenamiento personal"
                  sx={{
                    bgcolor: 'rgba(56, 189, 248, 0.15)',
                    color: '#E0F2FE',
                    border: '1px solid rgba(56, 189, 248, 0.32)',
                  }}
                />
              </Stack>
            </Stack>
          </Grid>

          <Grid size={{ xs: 12, sm: 6, md: 2.5 }}>
            <Box
              sx={{
                p: 2.25,
                height: '100%',
                borderRadius: '16px',
                bgcolor: 'rgba(255, 255, 255, 0.04)',
                border: '1px solid rgba(56, 189, 248, 0.14)',
              }}
            >
              <Stack spacing={1.35}>
                <Stack direction="row" spacing={1} sx={{ alignItems: 'center', mb: 0.25 }}>
                  <ExploreOutlinedIcon sx={{ fontSize: 18, color: DESIGN_TOKENS.colors.skyBlue }} />
                  <Typography variant="subtitle2" sx={{ color: '#FFFFFF', fontWeight: 700 }}>
                    Navegación
                  </Typography>
                </Stack>
                {[
                  { label: 'Inicio', to: '/' },
                  { label: 'Análisis de radiografías', to: '/xray-analysis' },
                  { label: 'Resultados de laboratorio', to: '/lab-analysis' },
                ].map((item) => (
                  <Link
                    key={item.to}
                    component={RouterLink}
                    to={item.to}
                    underline="none"
                    sx={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: 0.75,
                      color: 'rgba(226, 232, 240, 0.86)',
                      fontSize: '0.89rem',
                      fontWeight: 500,
                      transition: 'all 180ms ease',
                      '&:hover': {
                        color: DESIGN_TOKENS.colors.skyBlue,
                        transform: 'translateX(3px)',
                      },
                    }}
                  >
                    <ArrowForwardIosRoundedIcon sx={{ fontSize: 11, color: DESIGN_TOKENS.colors.emerald }} />
                    {item.label}
                  </Link>
                ))}
              </Stack>
            </Box>
          </Grid>

          <Grid size={{ xs: 12, sm: 6, md: 2.75 }}>
            <Box
              sx={{
                p: 2.25,
                height: '100%',
                borderRadius: '16px',
                bgcolor: 'rgba(16, 185, 129, 0.06)',
                border: '1px solid rgba(16, 185, 129, 0.18)',
              }}
            >
              <Stack spacing={1.2}>
                <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                  <ShieldOutlinedIcon sx={{ fontSize: 18, color: DESIGN_TOKENS.colors.emerald }} />
                  <Typography variant="subtitle2" sx={{ color: '#FFFFFF', fontWeight: 700 }}>
                    Privacidad de datos
                  </Typography>
                </Stack>
                <Typography variant="body2" sx={{ color: 'rgba(226, 232, 240, 0.80)', fontSize: '0.85rem' }}>
                  Acceso abierto sin cuentas de usuario. Las imágenes, edades y valores de laboratorio
                  se procesan temporalmente en memoria sin almacenamiento permanente ni persistencia
                  en el navegador.
                </Typography>
              </Stack>
            </Box>
          </Grid>

          <Grid size={{ xs: 12, md: 2.75 }}>
            <Box
              sx={{
                p: 2.25,
                height: '100%',
                borderRadius: '16px',
                bgcolor: 'rgba(56, 189, 248, 0.06)',
                border: '1px solid rgba(56, 189, 248, 0.18)',
              }}
            >
              <Stack spacing={1.2}>
                <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                  <LocalHospitalOutlinedIcon
                    sx={{ fontSize: 18, color: DESIGN_TOKENS.colors.skyBlue }}
                  />
                  <Typography variant="subtitle2" sx={{ color: '#FFFFFF', fontWeight: 700 }}>
                    Responsabilidad médica
                  </Typography>
                </Stack>
                <Typography variant="body2" sx={{ color: 'rgba(226, 232, 240, 0.80)', fontSize: '0.85rem' }}>
                  La información generada por Sanova es exclusivamente orientativa. No emite
                  diagnósticos médicos definitivos ni sustituye el criterio de un profesional de la
                  salud.
                </Typography>
              </Stack>
            </Box>
          </Grid>
        </Grid>

        <Divider sx={{ my: 4, borderColor: 'rgba(148, 163, 184, 0.22)' }} />

        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          spacing={1.5}
          sx={{ justifyContent: 'space-between', alignItems: { xs: 'flex-start', sm: 'center' } }}
        >
          <Typography variant="caption" sx={{ color: 'rgba(226, 232, 240, 0.74)' }}>
            Sanova — Proyecto académico de inteligencia artificial aplicada a la salud.
          </Typography>
          <Typography variant="caption" sx={{ color: 'rgba(226, 232, 240, 0.74)' }}>
            Uso académico e informativo · No sustituye atención médica profesional.
          </Typography>
        </Stack>
      </Container>
    </Box>
  );
}
