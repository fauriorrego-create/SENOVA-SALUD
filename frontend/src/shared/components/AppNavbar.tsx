import { useState } from 'react';
import {
  AppBar,
  Box,
  Button,
  Container,
  Divider,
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
import HomeOutlinedIcon from '@mui/icons-material/HomeOutlined';
import MonitorHeartOutlinedIcon from '@mui/icons-material/MonitorHeartOutlined';
import BiotechOutlinedIcon from '@mui/icons-material/BiotechOutlined';
import { Link as RouterLink, useLocation } from 'react-router-dom';
import { DESIGN_TOKENS } from '../../app/tokens';
import { SanovaLogo } from './SanovaLogo';
import { ServiceStatusPopover } from './ServiceStatusPopover';
import { useSystemHealth } from '../hooks/useSystemHealth';

const NAV_ITEMS = [
  {
    label: 'Inicio',
    path: '/',
    icon: <HomeOutlinedIcon fontSize="small" />,
    activeColor: '#FFFFFF',
    activeBg: 'linear-gradient(135deg, #0F2742 0%, #1B426F 100%)',
    mobileActiveBg: DESIGN_TOKENS.colors.skyBlueSoft,
    mobileActiveColor: DESIGN_TOKENS.colors.deepNavy,
    glow: '0 8px 18px -8px rgba(15, 39, 66, 0.45)',
  },
  {
    label: 'Radiografías',
    path: '/xray-analysis',
    icon: <MonitorHeartOutlinedIcon fontSize="small" />,
    activeColor: '#FFFFFF',
    activeBg: 'linear-gradient(135deg, #2563EB 0%, #0284C7 100%)',
    mobileActiveBg: DESIGN_TOKENS.colors.primaryBlueSoft,
    mobileActiveColor: DESIGN_TOKENS.colors.primaryBlue,
    glow: DESIGN_TOKENS.shadows.glowBlue,
  },
  {
    label: 'Laboratorio',
    path: '/lab-analysis',
    icon: <BiotechOutlinedIcon fontSize="small" />,
    activeColor: '#FFFFFF',
    activeBg: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
    mobileActiveBg: DESIGN_TOKENS.colors.softMint,
    mobileActiveColor: DESIGN_TOKENS.colors.medicalTealHover,
    glow: DESIGN_TOKENS.shadows.glowTeal,
  },
] as const;

export function AppNavbar() {
  const location = useLocation();
  const [drawerOpen, setDrawerOpen] = useState(false);
  const { health, loading, isReachable, refresh } = useSystemHealth();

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
          background:
            'linear-gradient(90deg, rgba(244, 249, 255, 0.94) 0%, rgba(255, 255, 255, 0.95) 50%, rgba(238, 252, 247, 0.94) 100%)',
          backdropFilter: 'blur(18px)',
          borderBottom: '1px solid rgba(15, 39, 66, 0.10)',
          boxShadow: '0 8px 24px -18px rgba(15, 39, 66, 0.25)',
          color: DESIGN_TOKENS.colors.textPrimary,
          '&::before': {
            content: '""',
            display: 'block',
            height: 3.5,
            background: DESIGN_TOKENS.gradients.spectrumLine,
          },
        }}
      >
        <Container maxWidth="xl">
          <Toolbar disableGutters sx={{ minHeight: { xs: 68, md: 74 }, gap: 2 }}>
            <Box
              component={RouterLink}
              to="/"
              aria-label="Sanova — Ir al inicio"
              sx={{
                textDecoration: 'none',
                display: 'inline-flex',
                alignItems: 'center',
                transition: 'transform 180ms ease',
                '&:hover': { transform: 'scale(1.015)' },
              }}
            >
              <SanovaLogo variant="dark" showTagline />
            </Box>

            <Box
              sx={{
                display: { xs: 'none', md: 'flex' },
                alignItems: 'center',
                ml: 4,
                p: 0.6,
                borderRadius: '15px',
                bgcolor: 'rgba(15, 39, 66, 0.05)',
                border: '1px solid rgba(15, 39, 66, 0.08)',
              }}
            >
              <Stack
                component="nav"
                aria-label="Navegación principal"
                direction="row"
                spacing={0.5}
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
                        px: 2.2,
                        py: 0.9,
                        borderRadius: '11px',
                        color: isActive ? item.activeColor : DESIGN_TOKENS.colors.deepNavy,
                        background: isActive ? item.activeBg : 'transparent',
                        fontWeight: isActive ? 700 : 600,
                        boxShadow: isActive ? item.glow : 'none',
                        '&:hover': {
                          background: isActive ? item.activeBg : 'rgba(255, 255, 255, 0.85)',
                          color: isActive ? item.activeColor : DESIGN_TOKENS.colors.primaryBlue,
                          transform: 'translateY(-1px)',
                        },
                      }}
                    >
                      {item.label}
                    </Button>
                  );
                })}
              </Stack>
            </Box>

            <Box sx={{ flexGrow: 1 }} />

            <ServiceStatusPopover
              health={health}
              loading={loading}
              isReachable={isReachable}
              onRefresh={refresh}
            />

            <IconButton
              aria-label="Abrir menú de navegación"
              onClick={() => setDrawerOpen(true)}
              sx={{
                display: { xs: 'inline-flex', md: 'none' },
                color: DESIGN_TOKENS.colors.deepNavy,
                bgcolor: '#FFFFFF',
                border: `1.5px solid ${DESIGN_TOKENS.colors.borderStrong}`,
                borderRadius: '12px',
                boxShadow: '0 4px 12px -6px rgba(15, 39, 66, 0.18)',
                '&:hover': {
                  bgcolor: DESIGN_TOKENS.colors.primaryBlueSoft,
                  borderColor: DESIGN_TOKENS.colors.primaryBlue,
                },
              }}
            >
              <MenuRoundedIcon />
            </IconButton>
          </Toolbar>
        </Container>
      </AppBar>

      <Drawer
        anchor="right"
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        slotProps={{
          paper: {
            sx: {
              width: 306,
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
                border: '1px solid rgba(255, 255, 255, 0.18)',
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
                <ListItem key={item.path} disablePadding sx={{ mb: 1 }}>
                  <ListItemButton
                    component={RouterLink}
                    to={item.path}
                    selected={isActive}
                    onClick={() => setDrawerOpen(false)}
                    aria-current={isActive ? 'page' : undefined}
                    sx={{
                      borderRadius: '13px',
                      bgcolor: '#FFFFFF',
                      border: `1px solid ${isActive ? 'transparent' : DESIGN_TOKENS.colors.border}`,
                      py: 1.25,
                      '&.Mui-selected': {
                        background: item.activeBg,
                        color: '#FFFFFF',
                        boxShadow: item.glow,
                        '&:hover': {
                          background: item.activeBg,
                        },
                        '& .MuiListItemIcon-root': {
                          color: '#FFFFFF',
                        },
                      },
                    }}
                  >
                    <ListItemIcon sx={{ minWidth: 38, color: item.mobileActiveColor }}>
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

          <Divider sx={{ my: 2.25 }} />

          <Box
            sx={{
              p: 1.75,
              borderRadius: '14px',
              bgcolor: '#FFFFFF',
              border: `1px solid ${DESIGN_TOKENS.colors.border}`,
            }}
          >
            <Stack spacing={1}>
              <Typography
                variant="caption"
                sx={{ color: DESIGN_TOKENS.colors.textSecondary, fontWeight: 700 }}
              >
                Estado de la plataforma
              </Typography>
              <ServiceStatusPopover
                health={health}
                loading={loading}
                isReachable={isReachable}
                onRefresh={refresh}
                compact
              />
            </Stack>
          </Box>
        </Box>
      </Drawer>
    </>
  );
}
