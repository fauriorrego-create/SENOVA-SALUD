import { Alert, AlertTitle, Box, Button, Stack, Typography } from '@mui/material';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import CloudOffOutlinedIcon from '@mui/icons-material/CloudOffOutlined';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import WarningAmberRoundedIcon from '@mui/icons-material/WarningAmberRounded';
import CheckCircleOutlineRoundedIcon from '@mui/icons-material/CheckCircleOutlineRounded';
import { DESIGN_TOKENS } from '../../app/tokens';

interface StatusBannerProps {
  severity: 'success' | 'warning' | 'error' | 'info';
  title: string;
  description: string;
  onRetry?: () => void;
  retryLabel?: string;
}

const SEVERITY_STYLE = {
  error: {
    bg: 'linear-gradient(135deg, #FEF2F2 0%, #FFF5F5 100%)',
    border: 'rgba(220, 38, 38, 0.30)',
    accent: DESIGN_TOKENS.colors.error,
    iconBg: '#FEE2E2',
  },
  warning: {
    bg: 'linear-gradient(135deg, #FFFBEB 0%, #FEF7DF 100%)',
    border: 'rgba(180, 83, 9, 0.30)',
    accent: DESIGN_TOKENS.colors.warning,
    iconBg: '#FEF3C7',
  },
  success: {
    bg: 'linear-gradient(135deg, #ECFDF5 0%, #E6FAF2 100%)',
    border: 'rgba(16, 185, 129, 0.36)',
    accent: DESIGN_TOKENS.colors.emeraldDark,
    iconBg: '#D1FAE5',
  },
  info: {
    bg: 'linear-gradient(135deg, #EFF6FF 0%, #E0F2FE 100%)',
    border: 'rgba(37, 99, 235, 0.28)',
    accent: DESIGN_TOKENS.colors.primaryBlue,
    iconBg: '#DBEAFE',
  },
} as const;

export function StatusBanner({
  severity,
  title,
  description,
  onRetry,
  retryLabel = 'Verificar disponibilidad',
}: StatusBannerProps) {
  const tone = SEVERITY_STYLE[severity];
  const rawIcon =
    severity === 'error' ? (
      <CloudOffOutlinedIcon fontSize="small" />
    ) : severity === 'success' ? (
      <CheckCircleOutlineRoundedIcon fontSize="small" />
    ) : severity === 'warning' ? (
      <WarningAmberRoundedIcon fontSize="small" />
    ) : (
      <InfoOutlinedIcon fontSize="small" />
    );

  return (
    <Alert
      severity={severity}
      icon={
        <Box
          sx={{
            width: 34,
            height: 34,
            borderRadius: '10px',
            display: 'grid',
            placeItems: 'center',
            bgcolor: tone.iconBg,
            color: tone.accent,
            border: `1px solid ${tone.border}`,
          }}
        >
          {rawIcon}
        </Box>
      }
      variant="outlined"
      sx={{
        flexWrap: { xs: 'wrap', sm: 'nowrap' },
        background: tone.bg,
        borderColor: tone.border,
        borderLeft: `4px solid ${tone.accent}`,
        py: 1.4,
        px: 2,
        '& .MuiAlert-action': {
          pl: { xs: 0, sm: 2 },
          pt: { xs: 1, sm: 0.5 },
          ml: { xs: 0, sm: 'auto' },
          width: { xs: '100%', sm: 'auto' },
        },
      }}
      action={
        onRetry ? (
          <Button
            size="small"
            variant="outlined"
            color="inherit"
            startIcon={<RefreshRoundedIcon fontSize="small" />}
            onClick={onRetry}
            sx={{
              whiteSpace: 'nowrap',
              mt: 0.25,
              bgcolor: '#FFFFFF',
              borderColor: tone.border,
              color: DESIGN_TOKENS.colors.deepNavy,
            }}
          >
            {retryLabel}
          </Button>
        ) : undefined
      }
    >
      <AlertTitle sx={{ fontWeight: 700, mb: 0.3, color: DESIGN_TOKENS.colors.deepNavy }}>
        {title}
      </AlertTitle>
      <Stack spacing={0.25}>
        <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textPrimary }}>
          {description}
        </Typography>
      </Stack>
    </Alert>
  );
}
