import { Box, Button, Container, Stack, Typography } from '@mui/material';
import MonitorHeartOutlinedIcon from '@mui/icons-material/MonitorHeartOutlined';
import BiotechOutlinedIcon from '@mui/icons-material/BiotechOutlined';
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded';
import { Link as RouterLink } from 'react-router-dom';
import { DESIGN_TOKENS } from '../../../app/tokens';

export function FinalCtaSection() {
  return (
    <Box
      component="section"
      sx={{
        py: { xs: 6.5, md: 9.5 },
        background:
          'linear-gradient(180deg, #E6F1FD 0%, #EBF4FA 50%, #DFECF8 100%)',
      }}
    >
      <Container maxWidth="xl">
        <Box
          sx={{
            borderRadius: '28px',
            p: { xs: 4, sm: 5.5, md: 6.5 },
            background: DESIGN_TOKENS.gradients.ctaBanner,
            color: '#FFFFFF',
            boxShadow: DESIGN_TOKENS.shadows.elevated,
            border: '1px solid rgba(56, 189, 248, 0.30)',
            position: 'relative',
            overflow: 'hidden',
            '&::before': {
              content: '""',
              position: 'absolute',
              left: -80,
              bottom: -80,
              width: 260,
              height: 260,
              borderRadius: '50%',
              border: '1px solid rgba(56, 189, 248, 0.24)',
              pointerEvents: 'none',
            },
            '&::after': {
              content: '""',
              position: 'absolute',
              right: -60,
              top: -60,
              width: 280,
              height: 280,
              borderRadius: '50%',
              background: 'radial-gradient(circle, rgba(209, 250, 229, 0.26) 0%, transparent 70%)',
              pointerEvents: 'none',
            },
          }}
        >
          <Stack
            direction={{ xs: 'column', md: 'row' }}
            spacing={3.5}
            sx={{
              alignItems: { xs: 'flex-start', md: 'center' },
              justifyContent: 'space-between',
              position: 'relative',
              zIndex: 1,
            }}
          >
            <Stack spacing={1.35} sx={{ maxWidth: 640 }}>
              <Typography
                variant="h3"
                component="h2"
                sx={{ fontSize: { xs: '1.7rem', md: '2.25rem' }, color: '#FFFFFF' }}
              >
                Explore los módulos de análisis de Sanova
              </Typography>
              <Typography variant="body1" sx={{ color: 'rgba(241, 245, 249, 0.92)' }}>
                Acceda directamente a la estación de radiografías o al análisis de resultados de
                laboratorio con cobertura por grupo poblacional y sin registros previos.
              </Typography>
            </Stack>

            <Stack
              direction={{ xs: 'column', sm: 'row' }}
              spacing={1.75}
              sx={{ width: { xs: '100%', md: 'auto' }, flexShrink: 0 }}
            >
              <Button
                component={RouterLink}
                to="/xray-analysis"
                variant="contained"
                color="inherit"
                size="large"
                startIcon={<MonitorHeartOutlinedIcon />}
                endIcon={<ArrowForwardRoundedIcon />}
                sx={{
                  background: '#FFFFFF',
                  backgroundImage: 'none',
                  color: DESIGN_TOKENS.colors.deepNavy,
                  boxShadow: '0 10px 26px rgba(15, 39, 66, 0.28)',
                  px: 3,
                  '&:hover': {
                    background: DESIGN_TOKENS.colors.softMint,
                    backgroundImage: 'none',
                    color: DESIGN_TOKENS.colors.deepNavy,
                    transform: 'translateY(-2px)',
                  },
                }}
              >
                Ir a radiografías
              </Button>
              <Button
                component={RouterLink}
                to="/lab-analysis"
                variant="outlined"
                size="large"
                startIcon={<BiotechOutlinedIcon />}
                endIcon={<ArrowForwardRoundedIcon />}
                sx={{
                  color: '#FFFFFF',
                  borderColor: 'rgba(209, 250, 229, 0.78)',
                  bgcolor: 'rgba(16, 185, 129, 0.22)',
                  backdropFilter: 'blur(6px)',
                  px: 3,
                  '&:hover': {
                    borderColor: '#FFFFFF',
                    bgcolor: 'rgba(16, 185, 129, 0.36)',
                    transform: 'translateY(-2px)',
                  },
                }}
              >
                Ir a laboratorio
              </Button>
            </Stack>
          </Stack>
        </Box>
      </Container>
    </Box>
  );
}
