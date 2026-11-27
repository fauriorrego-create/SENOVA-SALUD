import type { ReactNode } from 'react';
import { Box } from '@mui/material';
import { AppNavbar } from './AppNavbar';
import { AppFooter } from './AppFooter';

interface AppLayoutProps {
  children: ReactNode;
}

export function AppLayout({ children }: AppLayoutProps) {
  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        flexDirection: 'column',
        overflowX: 'hidden',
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
