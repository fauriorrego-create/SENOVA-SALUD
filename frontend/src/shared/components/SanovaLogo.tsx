import { Box, Stack, Typography } from '@mui/material';
import sanovaMark from '../../assets/sanova-mark.svg';
import { DESIGN_TOKENS } from '../../app/tokens';

interface SanovaLogoProps {
  variant?: 'dark' | 'light';
  showTagline?: boolean;
  size?: 'md' | 'lg';
}

export function SanovaLogo({
  variant = 'dark',
  showTagline = false,
  size = 'md',
}: SanovaLogoProps) {
  const isLight = variant === 'light';
  const markSize = size === 'lg' ? 46 : 42;

  return (
    <Stack
      direction="row"
      spacing={1.5}
      sx={{
        alignItems: 'center',
        userSelect: 'none',
        '&:hover .sanova-logo-mark': {
          transform: 'scale(1.06) rotate(-2deg)',
          boxShadow: isLight
            ? '0 10px 26px -4px rgba(56, 189, 248, 0.48)'
            : '0 10px 24px -6px rgba(37, 99, 235, 0.38)',
        },
        '&:hover .sanova-logo-wordmark': {
          letterSpacing: '-0.025em',
        },
      }}
    >
      <Box
        className="sanova-logo-mark"
        sx={{
          width: markSize,
          height: markSize,
          borderRadius: '13px',
          flexShrink: 0,
          position: 'relative',
          display: 'grid',
          placeItems: 'center',
          boxShadow: isLight
            ? '0 8px 20px -4px rgba(16, 185, 129, 0.34)'
            : '0 8px 18px -6px rgba(15, 39, 66, 0.28)',
          transition: 'transform 220ms cubic-bezier(0.22, 1, 0.36, 1), box-shadow 220ms ease',
        }}
      >
        <Box
          component="img"
          src={sanovaMark}
          alt="Emblema de Sanova"
          sx={{
            width: '100%',
            height: '100%',
            display: 'block',
            borderRadius: '13px',
          }}
        />
      </Box>

      <Box sx={{ lineHeight: 1.05 }}>
        <Typography
          className="sanova-logo-wordmark"
          variant="h6"
          component="span"
          sx={{
            display: 'inline-flex',
            alignItems: 'baseline',
            fontFamily: '"Plus Jakarta Sans", "Inter", sans-serif',
            fontWeight: 800,
            fontSize: size === 'lg' ? '1.42rem' : '1.32rem',
            letterSpacing: '-0.035em',
            lineHeight: 1.05,
            transition: 'letter-spacing 220ms ease',
            color: isLight ? '#FFFFFF' : DESIGN_TOKENS.colors.deepNavy,
          }}
        >
          San
          <Box
            component="span"
            sx={{
              background: isLight
                ? 'linear-gradient(90deg, #38BDF8 0%, #D1FAE5 100%)'
                : 'linear-gradient(90deg, #2563EB 0%, #0D9488 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}
          >
            ova
          </Box>
        </Typography>

        {showTagline && (
          <Typography
            variant="caption"
            component="span"
            sx={{
              display: 'block',
              mt: 0.25,
              color: isLight ? 'rgba(209, 250, 229, 0.90)' : DESIGN_TOKENS.colors.medicalTealHover,
              fontWeight: 600,
              letterSpacing: '0.03em',
              fontSize: size === 'lg' ? '0.73rem' : '0.71rem',
              lineHeight: 1.15,
            }}
          >
            IA clínica orientativa
          </Typography>
        )}
      </Box>
    </Stack>
  );
}
