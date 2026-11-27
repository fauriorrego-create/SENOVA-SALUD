import { Box, LinearProgress, Paper, Skeleton, Stack, Typography } from '@mui/material';
import AutoAwesomeOutlinedIcon from '@mui/icons-material/AutoAwesomeOutlined';
import { DESIGN_TOKENS } from '../../app/tokens';

interface LoadingStateProps {
  title: string;
  description?: string;
  variant?: 'progress' | 'skeleton';
}

export function LoadingState({
  title,
  description,
  variant = 'progress',
}: LoadingStateProps) {
  if (variant === 'skeleton') {
    return (
      <Paper
        variant="outlined"
        sx={{
          p: 3,
          background: DESIGN_TOKENS.gradients.cardBlueSurface,
          borderColor: 'rgba(37, 99, 235, 0.18)',
          boxShadow: DESIGN_TOKENS.shadows.card,
        }}
      >
        <Stack spacing={2}>
          <Skeleton variant="text" width="44%" height={28} sx={{ bgcolor: 'rgba(15, 39, 66, 0.09)' }} />
          <Skeleton variant="rounded" height={54} sx={{ borderRadius: '12px', bgcolor: 'rgba(37, 99, 235, 0.08)' }} />
          <Skeleton variant="rounded" height={54} sx={{ borderRadius: '12px', bgcolor: 'rgba(13, 148, 136, 0.08)' }} />
          <Skeleton variant="rounded" height={54} sx={{ borderRadius: '12px', bgcolor: 'rgba(56, 189, 248, 0.08)' }} />
        </Stack>
      </Paper>
    );
  }

  return (
    <Paper
      variant="outlined"
      role="status"
      aria-live="polite"
      className="sanova-fade-in"
      sx={{
        p: 3,
        background: 'linear-gradient(145deg, #0F2742 0%, #14375C 60%, #0D4B52 100%)',
        color: '#FFFFFF',
        borderColor: 'rgba(56, 189, 248, 0.34)',
        boxShadow: DESIGN_TOKENS.shadows.elevated,
      }}
    >
      <Stack spacing={1.75}>
        <Stack direction="row" spacing={1.5} sx={{ alignItems: 'center' }}>
          <Box
            sx={{
              width: 38,
              height: 38,
              borderRadius: '11px',
              display: 'grid',
              placeItems: 'center',
              bgcolor: 'rgba(56, 189, 248, 0.16)',
              border: '1px solid rgba(56, 189, 248, 0.34)',
              color: DESIGN_TOKENS.colors.skyBlue,
              animation: 'sanovaPulseSoft 1.8s ease-in-out infinite',
            }}
          >
            <AutoAwesomeOutlinedIcon fontSize="small" />
          </Box>
          <Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 700, color: '#FFFFFF' }}>
              {title}
            </Typography>
            {description && (
              <Typography variant="body2" sx={{ color: 'rgba(226, 232, 240, 0.86)' }}>
                {description}
              </Typography>
            )}
          </Box>
        </Stack>
        <Box sx={{ pt: 0.5 }}>
          <LinearProgress
            sx={{
              height: 8,
              bgcolor: 'rgba(255, 255, 255, 0.14)',
            }}
          />
        </Box>
      </Stack>
    </Paper>
  );
}
