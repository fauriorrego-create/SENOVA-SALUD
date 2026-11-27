import { Box, Chip, Stack, Typography } from '@mui/material';
import { DESIGN_TOKENS } from '../../app/tokens';

interface SectionHeaderProps {
  eyebrow: string;
  title: string;
  subtitle?: string;
  align?: 'left' | 'center';
  light?: boolean;
  tone?: 'blue' | 'teal';
}

export function SectionHeader({
  eyebrow,
  title,
  subtitle,
  align = 'left',
  light = false,
  tone = 'teal',
}: SectionHeaderProps) {
  const isCentered = align === 'center';
  const chipBg = light
    ? 'rgba(56, 189, 248, 0.16)'
    : tone === 'teal'
      ? DESIGN_TOKENS.colors.softMint
      : DESIGN_TOKENS.colors.skyBlueSoft;
  const chipColor = light
    ? DESIGN_TOKENS.colors.skyBlue
    : tone === 'teal'
      ? DESIGN_TOKENS.colors.medicalTealHover
      : DESIGN_TOKENS.colors.primaryBlue;

  const accentBar = light
    ? 'linear-gradient(90deg, #38BDF8 0%, #10B981 100%)'
    : tone === 'teal'
      ? 'linear-gradient(90deg, #0D9488 0%, #10B981 100%)'
      : 'linear-gradient(90deg, #2563EB 0%, #38BDF8 100%)';

  return (
    <Stack
      spacing={1.5}
      sx={{
        alignItems: isCentered ? 'center' : 'flex-start',
        textAlign: isCentered ? 'center' : 'left',
        maxWidth: isCentered ? 780 : 720,
        mx: isCentered ? 'auto' : 0,
      }}
    >
      <Chip
        label={eyebrow}
        size="small"
        sx={{
          height: 'auto',
          '& .MuiChip-label': { whiteSpace: 'normal', py: 0.4 },
          bgcolor: chipBg,
          color: chipColor,
          border: `1px solid ${
            light
              ? 'rgba(56, 189, 248, 0.36)'
              : tone === 'teal'
                ? 'rgba(13, 148, 136, 0.32)'
                : 'rgba(37, 99, 235, 0.28)'
          }`,
          fontWeight: 700,
          fontSize: '0.73rem',
          letterSpacing: '0.05em',
          textTransform: 'uppercase',
          px: 1.1,
          boxShadow: light ? '0 0 18px rgba(56, 189, 248, 0.16)' : 'none',
        }}
      />

      <Typography
        variant="h2"
        component="h2"
        sx={{
          fontSize: { xs: '1.82rem', sm: '2.25rem', md: '2.55rem' },
          color: light ? '#FFFFFF' : DESIGN_TOKENS.colors.deepNavy,
        }}
      >
        {title}
      </Typography>

      <Box
        aria-hidden="true"
        sx={{
          width: 64,
          height: 4,
          borderRadius: 999,
          background: accentBar,
        }}
      />

      {subtitle && (
        <Box sx={{ maxWidth: 660 }}>
          <Typography
            variant="body1"
            sx={{
              color: light ? 'rgba(226, 232, 240, 0.88)' : DESIGN_TOKENS.colors.textSecondary,
              fontSize: { xs: '0.975rem', md: '1.05rem' },
            }}
          >
            {subtitle}
          </Typography>
        </Box>
      )}
    </Stack>
  );
}
