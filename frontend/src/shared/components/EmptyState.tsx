import type { ReactNode } from 'react';
import { Box, Paper, Stack, Typography } from '@mui/material';
import { DESIGN_TOKENS } from '../../app/tokens';

interface EmptyStateProps {
  icon: ReactNode;
  title: string;
  description: string;
  action?: ReactNode;
}

export function EmptyState({ icon, title, description, action }: EmptyStateProps) {
  return (
    <Paper
      variant="outlined"
      className="sanova-fade-in"
      sx={{
        p: { xs: 3.5, sm: 4.5 },
        textAlign: 'center',
        borderStyle: 'dashed',
        borderWidth: 1.5,
        borderColor: 'rgba(37, 99, 235, 0.28)',
        background:
          'radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.14), transparent 55%), linear-gradient(160deg, #F0F7FF 0%, #FFFFFF 55%, #ECFDF5 100%)',
        boxShadow: DESIGN_TOKENS.shadows.card,
      }}
    >
      <Stack spacing={1.75} sx={{ alignItems: 'center', maxWidth: 450, mx: 'auto' }}>
        <Box
          sx={{
            width: 62,
            height: 62,
            borderRadius: '16px',
            display: 'grid',
            placeItems: 'center',
            background: 'linear-gradient(135deg, #2563EB 0%, #0D9488 100%)',
            color: '#FFFFFF',
            boxShadow: '0 10px 24px -10px rgba(37, 99, 235, 0.48)',
          }}
        >
          {icon}
        </Box>
        <Typography variant="h6" sx={{ color: DESIGN_TOKENS.colors.deepNavy }}>
          {title}
        </Typography>
        <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
          {description}
        </Typography>
        {action && <Box sx={{ pt: 1 }}>{action}</Box>}
      </Stack>
    </Paper>
  );
}
