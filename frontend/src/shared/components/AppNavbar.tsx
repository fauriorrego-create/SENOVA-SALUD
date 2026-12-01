import { useState } from 'react';
import {
  AppBar,
  Box,
  Button,
  Container,
  Drawer,
  IconButton,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Stack,
  Toolbar,
  Typography,
} from '@mui/material';
import MenuRoundedIcon from '@mui/icons-material/MenuRounded';
import CloseRoundedIcon from '@mui/icons-material/CloseRounded';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import MonitorHeartRoundedIcon from '@mui/icons-material/MonitorHeartRounded';
import BiotechRoundedIcon from '@mui/icons-material/BiotechRounded';
import { Link as RouterLink, useLocation } from 'react-router-dom';
import { DESIGN_TOKENS } from '../../app/tokens';
import { SanovaLogo } from './SanovaLogo';

const NAV_ITEMS = [
  {
    label: 'Inicio',
    path: '/',
    icon: <HomeRoundedIcon fontSize="small" />,
    activeBg: 'linear-gradient(135deg, #0F2742 0%, #1C4574 100%)',
    activeBorder: 'rgba(56, 189, 248, 0.36)',
    mobileIconColor: DESIGN_TOKENS.colors.deepNavy,
    glow: '0 8px 20px -8px rgba(15, 39, 66, 0.50)',
  },
  {
    label: 'Radiografías',
    path: '/xray-analysis',
    icon: <MonitorHeartRoundedIcon fontSize="small" />,
    activeBg: 'linear-gradient(135deg, #2563EB 0%, #0284C7 100%)',
    activeBorder: 'rgba(56, 189, 248, 0.45)',
    mobileIconColor: DESIGN_TOKENS.colors.primaryBlue,
    glow: DESIGN_TOKENS.shadows.glowBlue,
  },
  {
    label: 'Laboratorio',
    path: '/lab-analysis',
    icon: <BiotechRoundedIcon fontSize="small" />,
    activeBg: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
    activeBorder: 'rgba(209, 250, 229, 0.48)',
    mobileIconColor: DESIGN_TOKENS.colors.medicalTealHover,
    glow: DESIGN_TOKENS.shadows.glowTeal,
  },
] as const;

export function AppNavbar() {
  const location = useLocation();
  const [drawerOpen, setDrawerOpen] = useState(false);

  return (
    <>
      <Box
        component="a"
        href="#main-content"
        sx={{
          position: 'absolute',
          left: -9999,
          top: 8,
          zIndex: 1400,
          bgcolor: DESIGN_TOKENS.colors.deepNavy,
          color: '#FFFFFF',
          px: 2,
          py: 1,
          borderRadius: 2,
          textDecoration: 'none',
          '&:focus': {
            left: 12,
          },
        }}
      >
        Ir al contenido principal
      </Box>

      <AppBar
        position="sticky"
        elevation={0}
        sx={{
          top: 0,
          background:
            'linear-gradient(90deg, rgba(244, 249, 255, 0.86) 0%, rgba(255, 255, 255, 0.88) 50%, rgba(236, 252, 246, 0.86) 100%)',
          backdropFilter: 'blur(20px) saturate(160%)',
          WebkitBackdropFilter: 'blur(20px) saturate(160%)',
          borderBottom: '1px solid rgba(15, 39, 66, 0.09)',
          boxShadow: '0 10px 30px -20px rgba(15, 39, 66, 0.28)',
          color: DESIGN_TOKENS.colors.textPrimary,
          '&::before': {
            content: '""',
            display: 'block',
            height: 3,
            background: DESIGN_TOKENS.gradients.spectrumLine,
          },
        }}
      >
        <Container maxWidth="xl">
          <Toolbar
            disableGutters
            sx={{
              minHeight: { xs: 65, md: 73 },
              height: { xs: 65, md: 73 },
              display: 'grid',
              gridTemplateColumns: { xs: '1fr auto', md: '1fr auto 1fr' },
              alignItems: 'center',
              gap: 2,
            }}
          >
            {/* Left: Brand Identity */}
            <Box sx={{ justifySelf: 'start' }}>
              <Box
                component={RouterLink}
                to="/"
                aria-label="Sanova — Ir al inicio"
                sx={{
                  textDecoration: 'none',
                  display: 'inline-flex',
                  alignItems: 'center',
                  borderRadius: '14px',
                  py: 0.4,
                  pr: 0.75,
                }}
              >
                <SanovaLogo variant="dark" showTagline />
              </Box>
            </Box>

            {/* Center: Balanced Glassmorphic Navigation Capsule */}
            <Box
              sx={{
                display: { xs: 'none', md: 'flex' },
                justifySelf: 'center',
                alignItems: 'center',
                p: 0.65,
                borderRadius: '16px',
                background: 'rgba(15, 39, 66, 0.045)',
                border: '1px solid rgba(15, 39, 66, 0.09)',
                boxShadow: 'inset 0 1px 2px rgba(15, 39, 66, 0.05)',
              }}
            >
              <Stack
                component="nav"
                aria-label="Navegación principal"
                direction="row"
                spacing={0.75}
                sx={{ alignItems: 'center' }}
              >
                {NAV_ITEMS.map((item) => {
                  const isActive = location.pathname === item.path;
                  return (
                    <Button
                      key={item.path}
                      component={RouterLink}
                      to={item.path}
                      aria-current={isActive ? 'page' : undefined}
                      startIcon={item.icon}
                      sx={{
                        px: { md: 2.5, lg: 3 },
                        py: 1,
                        minWidth: { md: 124, lg: 138 },
                        borderRadius: '12px',
                        fontSize: '0.92rem',
                        color: isActive ? '#FFFFFF' : DESIGN_TOKENS.colors.deepNavy,
                        background: isActive ? item.activeBg : 'transparent',
                        border: `1px solid ${isActive ? item.activeBorder : 'transparent'}`,
                        fontWeight: isActive ? 700 : 600,
                        boxShadow: isActive ? item.glow : 'none',
                        position: 'relative',
                        transition:
                          'transform 200ms cubic-bezier(0.22, 1, 0.36, 1), background 200ms ease, color 180ms ease, box-shadow 200ms ease, border-color 180ms ease',
                        '& .MuiButton-startIcon': {
                          color: isActive ? '#FFFFFF' : item.mobileIconColor,
                          transition: 'transform 200ms ease, color 180ms ease',
                        },
                        '&:hover': {
                          background: isActive ? item.activeBg : 'rgba(255, 255, 255, 0.90)',
                          color: isActive ? '#FFFFFF' : DESIGN_TOKENS.colors.primaryBlue,
                          borderColor: isActive ? item.activeBorder : 'rgba(37, 99, 235, 0.22)',
                          boxShadow: isActive
                            ? item.glow
                            : '0 6px 16px -10px rgba(15, 39, 66, 0.22)',
                          transform: 'translateY(-1.5px)',
                          '& .MuiButton-startIcon': {
                            transform: 'scale(1.08)',
                          },
                        },
                        '&:active': {
                          transform: 'translateY(0)',
                        },
                      }}
                    >
                      {item.label}
                    </Button>
                  );
                })}
              </Stack>
            </Box>

            {/* Right: Symmetry spacer on desktop / Menu button on mobile */}
            <Box sx={{ justifySelf: 'end', display: 'flex', alignItems: 'center' }}>
              <IconButton
                aria-label="Abrir menú de navegación"
                onClick={() => setDrawerOpen(true)}
                sx={{
                  display: { xs: 'inline-flex', md: 'none' },
                  color: DESIGN_TOKENS.colors.deepNavy,
                  bgcolor: 'rgba(255, 255, 255, 0.90)',
                  border: `1.5px solid ${DESIGN_TOKENS.colors.borderStrong}`,
                  borderRadius: '12px',
                  width: 42,
                  height: 42,
                  boxShadow: '0 4px 12px -6px rgba(15, 39, 66, 0.18)',
                  transition: 'all 180ms ease',
                  '&:hover': {
                    bgcolor: DESIGN_TOKENS.colors.primaryBlueSoft,
                    borderColor: DESIGN_TOKENS.colors.primaryBlue,
                    color: DESIGN_TOKENS.colors.primaryBlue,
                  },
                }}
              >
                <MenuRoundedIcon />
              </IconButton>
            </Box>
          </Toolbar>
        </Container>
      </AppBar>

      {/* Mobile Drawer */}
      <Drawer
        anchor="right"
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        slotProps={{
          paper: {
            sx: {
              width: 300,
              bgcolor: '#F1F5F9',
              overflow: 'hidden',
            },
          },
        }}
      >
        <Box
          sx={{
            p: 2.5,
            background: DESIGN_TOKENS.gradients.hero,
            color: '#FFFFFF',
            borderBottom: '2px solid rgba(56, 189, 248, 0.35)',
          }}
        >
          <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
            <SanovaLogo variant="light" showTagline />
            <IconButton
              aria-label="Cerrar menú de navegación"
              onClick={() => setDrawerOpen(false)}
              sx={{
                color: '#FFFFFF',
                bgcolor: 'rgba(255, 255, 255, 0.12)',
                border: '1px solid rgba(255, 255, 255, 0.22)',
              }}
            >
              <CloseRoundedIcon fontSize="small" />
            </IconButton>
          </Stack>
        </Box>

        <Box sx={{ p: 2.25 }}>
          <List component="nav" aria-label="Menú móvil" sx={{ p: 0 }}>
            {NAV_ITEMS.map((item) => {
              const isActive = location.pathname === item.path;
              return (
                <ListItem key={item.path} disablePadding sx={{ mb: 1.15 }}>
                  <ListItemButton
                    component={RouterLink}
                    to={item.path}
                    selected={isActive}
                    onClick={() => setDrawerOpen(false)}
                    aria-current={isActive ? 'page' : undefined}
                    sx={{
                      borderRadius: '14px',
                      bgcolor: '#FFFFFF',
                      border: `1px solid ${isActive ? 'transparent' : DESIGN_TOKENS.colors.border}`,
                      py: 1.35,
                      px: 2,
                      boxShadow: isActive
                        ? item.glow
                        : '0 2px 8px -6px rgba(15, 39, 66, 0.12)',
                      '&.Mui-selected': {
                        background: item.activeBg,
                        color: '#FFFFFF',
                        '&:hover': {
                          background: item.activeBg,
                        },
                        '& .MuiListItemIcon-root': {
                          color: '#FFFFFF',
                        },
                      },
                    }}
                  >
                    <ListItemIcon sx={{ minWidth: 38, color: item.mobileIconColor }}>
                      {item.icon}
                    </ListItemIcon>
                    <ListItemText
                      primary={
                        <Typography variant="body2" sx={{ fontWeight: isActive ? 700 : 600 }}>
                          {item.label}
                        </Typography>
                      }
                    />
                  </ListItemButton>
                </ListItem>
              );
            })}
          </List>
        </Box>
      </Drawer>
    </>
  );
}
