import type { ReactNode } from 'react';
import { Box } from '@mui/material';
import { AppNavbar } from './AppNavbar';
import { AppFooter } from './AppFooter';
import { useSystemHealth } from '../hooks/useSystemHealth';

interface AppLayoutProps {
  children: ReactNode;
}

export function AppLayout({ children }: AppLayoutProps) {
  // Keep background system health verification active internally without rendering navbar badge
  useSystemHealth();

  return (
    <Box
      sx={{
        minHeight: '100svh',
        display: 'flex',
        flexDirection: 'column',
        overflowX: 'clip',
      }}
    >
      <AppNavbar />
      <Box component="main" id="main-content" sx={{ flexGrow: 1 }}>
        {children}
      </Box>
      <AppFooter />
    </Box>
  );
}
