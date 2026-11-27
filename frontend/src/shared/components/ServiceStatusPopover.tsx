import { useState } from 'react';
import type { MouseEvent } from 'react';
import {
  Box,
  Button,
  Chip,
  Popover,
  Stack,
  Typography,
} from '@mui/material';
import FiberManualRecordIcon from '@mui/icons-material/FiberManualRecord';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import KeyboardArrowDownRoundedIcon from '@mui/icons-material/KeyboardArrowDownRounded';
import DnsOutlinedIcon from '@mui/icons-material/DnsOutlined';
import { DESIGN_TOKENS } from '../../app/tokens';
import type { HealthResponse, ServiceAvailability } from '../types/api.types';

interface ServiceStatusPopoverProps {
  health: HealthResponse | null;
  loading: boolean;
  isReachable: boolean;
  onRefresh: () => void;
  compact?: boolean;
}

function mapComponentBadge(status: ServiceAvailability | undefined): {
  label: string;
  color: string;
  bg: string;
  border: string;
} {
  if (status === 'operational') {
    return {
      label: 'Disponible',
      color: DESIGN_TOKENS.colors.success,
      bg: DESIGN_TOKENS.colors.successSoft,
      border: 'rgba(16, 185, 129, 0.34)',
    };
  }
  if (status === 'not_configured') {
    return {
      label: 'Pendiente de configuración',
      color: DESIGN_TOKENS.colors.warning,
      bg: DESIGN_TOKENS.colors.warningSoft,
      border: 'rgba(180, 83, 9, 0.28)',
    };
  }
  return {
    label: 'No disponible',
    color: DESIGN_TOKENS.colors.error,
    bg: DESIGN_TOKENS.colors.errorSoft,
    border: 'rgba(220, 38, 38, 0.28)',
  };
}

export function ServiceStatusPopover({
  health,
  loading,
  isReachable,
  onRefresh,
  compact = false,
}: ServiceStatusPopoverProps) {
  const [anchorEl, setAnchorEl] = useState<HTMLElement | null>(null);

  const open = Boolean(anchorEl);

  const handleOpen = (event: MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  const handleClose = () => {
    setAnchorEl(null);
  };

  const summary = loading
    ? {
        label: 'Verificando servicios',
        dotColor: DESIGN_TOKENS.colors.skyBlue,
        bg: 'linear-gradient(135deg, #EFF6FF 0%, #E0F2FE 100%)',
        border: 'rgba(56, 189, 248, 0.35)',
        pulse: true,
      }
    : !isReachable
      ? {
          label: 'Sistema no disponible',
          dotColor: DESIGN_TOKENS.colors.error,
          bg: 'linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 100%)',
          border: 'rgba(220, 38, 38, 0.30)',
          pulse: false,
        }
      : health?.status === 'operational'
        ? {
            label: 'Sistema operativo',
            dotColor: DESIGN_TOKENS.colors.emerald,
            bg: 'linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%)',
            border: 'rgba(16, 185, 129, 0.42)',
            pulse: true,
          }
        : {
            label: 'Parcialmente disponible',
            dotColor: DESIGN_TOKENS.colors.warning,
            bg: 'linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%)',
            border: 'rgba(180, 83, 9, 0.32)',
            pulse: false,
          };

  const rows = [
    {
      name: 'API REST',
      subtitle: 'FastAPI / OpenAPI v1',
      status: isReachable ? health?.api.status : ('unavailable' as ServiceAvailability),
    },
    {
      name: 'Base de datos',
      subtitle: 'PostgreSQL en Supabase (TLS)',
      status: isReachable ? health?.database.status : ('unavailable' as ServiceAvailability),
    },
    {
      name: 'Reglas de laboratorio',
      subtitle: 'Motor principal verificado',
      status: isReachable
        ? (health?.labRules?.status ?? health?.models.lab.status)
        : ('unavailable' as ServiceAvailability),
    },
    {
      name: 'Modelo ML laboratorio',
      subtitle: 'Demo experimental NHANES',
      status: isReachable ? health?.models.lab.status : ('unavailable' as ServiceAvailability),
    },
    {
      name: 'Modelo DL radiografías',
      subtitle: 'DenseNet-121 preentrenado',
      status: isReachable ? health?.models.xray.status : ('unavailable' as ServiceAvailability),
    },
  ];

  return (
    <>
      <Chip
        onClick={handleOpen}
        aria-haspopup="true"
        aria-expanded={open ? 'true' : undefined}
        size="small"
        icon={
          <FiberManualRecordIcon
            sx={{
              fontSize: '0.66rem !important',
              color: `${summary.dotColor} !important`,
              animation: summary.pulse ? 'sanovaPulseSoft 2.2s ease-in-out infinite' : 'none',
            }}
          />
        }
        deleteIcon={
          <KeyboardArrowDownRoundedIcon
            sx={{
              fontSize: '1rem !important',
              color: `${DESIGN_TOKENS.colors.deepNavy} !important`,
              transition: 'transform 180ms ease',
              transform: open ? 'rotate(180deg)' : 'rotate(0deg)',
            }}
          />
        }
        onDelete={handleOpen}
        label={summary.label}
        sx={{
          display: compact ? 'inline-flex' : { xs: 'none', sm: 'inline-flex' },
          background: summary.bg,
          color: DESIGN_TOKENS.colors.deepNavy,
          border: `1.5px solid ${summary.border}`,
          cursor: 'pointer',
          fontWeight: 700,
          height: 32,
          px: 0.5,
          boxShadow: '0 4px 12px -6px rgba(15, 39, 66, 0.16)',
          '&:hover': {
            transform: 'translateY(-1px)',
            boxShadow: '0 8px 18px -8px rgba(15, 39, 66, 0.24)',
          },
        }}
      />

      <Popover
        open={open}
        anchorEl={anchorEl}
        onClose={handleClose}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
        transformOrigin={{ vertical: 'top', horizontal: 'right' }}
        slotProps={{
          paper: {
            sx: {
              mt: 1.25,
              width: 332,
              overflow: 'hidden',
              borderRadius: '18px',
              border: `1px solid rgba(56, 189, 248, 0.30)`,
              boxShadow: DESIGN_TOKENS.shadows.elevated,
              bgcolor: '#FFFFFF',
            },
          },
        }}
      >
        <Box
          sx={{
            px: 2.25,
            py: 1.75,
            background: DESIGN_TOKENS.gradients.xrayHeader,
            color: '#FFFFFF',
          }}
        >
          <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 32,
                height: 32,
                borderRadius: '9px',
                display: 'grid',
                placeItems: 'center',
                bgcolor: 'rgba(56, 189, 248, 0.18)',
                border: '1px solid rgba(56, 189, 248, 0.34)',
                color: DESIGN_TOKENS.colors.skyBlue,
              }}
            >
              <DnsOutlinedIcon sx={{ fontSize: 18 }} />
            </Box>
            <Box>
              <Typography variant="subtitle2" sx={{ fontWeight: 700, color: '#FFFFFF' }}>
                Disponibilidad de componentes
              </Typography>
              <Typography variant="caption" sx={{ color: 'rgba(226, 232, 240, 0.84)' }}>
                Estado consultado en tiempo real desde el servidor de Sanova.
              </Typography>
            </Box>
          </Stack>
        </Box>

        <Stack spacing={1.5} sx={{ p: 2, bgcolor: '#F4F8FC' }}>
          <Stack spacing={0.9}>
            {rows.map((row) => {
              const badge = mapComponentBadge(row.status);
              return (
                <Stack
                  key={row.name}
                  direction="row"
                  sx={{
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: 1,
                    p: 1.1,
                    borderRadius: '11px',
                    bgcolor: '#FFFFFF',
                    border: `1px solid ${DESIGN_TOKENS.colors.border}`,
                  }}
                >
                  <Box>
                    <Typography
                      variant="body2"
                      sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 600, lineHeight: 1.25 }}
                    >
                      {row.name}
                    </Typography>
                    <Typography
                      variant="caption"
                      sx={{ color: DESIGN_TOKENS.colors.textSecondary, display: 'block', lineHeight: 1.2 }}
                    >
                      {row.subtitle}
                    </Typography>
                  </Box>
                  <Chip
                    size="small"
                    label={badge.label}
                    sx={{
                      bgcolor: badge.bg,
                      color: badge.color,
                      border: `1px solid ${badge.border}`,
                      fontSize: '0.71rem',
                      height: 24,
                    }}
                  />
                </Stack>
              );
            })}
          </Stack>

          <Button
            size="small"
            variant="contained"
            color="primary"
            startIcon={<RefreshRoundedIcon fontSize="small" />}
            onClick={() => {
              onRefresh();
            }}
            fullWidth
          >
            Actualizar disponibilidad
          </Button>
        </Stack>
      </Popover>
    </>
  );
}
