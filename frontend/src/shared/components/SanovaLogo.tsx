import { Box, Stack, Typography } from '@mui/material';
import sanovaMark from '../../assets/sanova-mark.svg';
import { DESIGN_TOKENS } from '../../app/tokens';

interface SanovaLogoProps {
  variant?: 'dark' | 'light';
  showTagline?: boolean;
}

export function SanovaLogo({ variant = 'dark', showTagline = false }: SanovaLogoProps) {
  const isLight = variant === 'light';

  return (
    <Stack direction="row" spacing={1.4} sx={{ alignItems: 'center' }}>
      <Box
        component="img"
        src={sanovaMark}
        alt="Emblema de Sanova"
        sx={{
          width: 40,
          height: 40,
          borderRadius: '11px',
          flexShrink: 0,
          boxShadow: isLight
            ? '0 6px 18px rgba(16, 185, 129, 0.30)'
            : '0 6px 16px rgba(15, 39, 66, 0.18)',
        }}
      />
      <Box sx={{ lineHeight: 1.1 }}>
        <Typography
          variant="h6"
          component="span"
          sx={{
            display: 'block',
            fontWeight: 800,
            fontSize: '1.22rem',
            letterSpacing: '-0.03em',
            color: isLight ? '#FFFFFF' : DESIGN_TOKENS.colors.deepNavy,
          }}
        >
          Sanova
        </Typography>
        {showTagline && (
          <Typography
            variant="caption"
            component="span"
            sx={{
              display: 'block',
              color: isLight ? DESIGN_TOKENS.colors.softMint : DESIGN_TOKENS.colors.medicalTeal,
              fontWeight: 600,
              letterSpacing: '0.02em',
              fontSize: '0.7rem',
            }}
          >
            IA clínica orientativa
          </Typography>
        )}
      </Box>
    </Stack>
  );
}
