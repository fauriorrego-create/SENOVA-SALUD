import { Alert, AlertTitle, Box, Stack, Typography } from '@mui/material';
import HealthAndSafetyOutlinedIcon from '@mui/icons-material/HealthAndSafetyOutlined';
import { DESIGN_TOKENS } from '../../app/tokens';

interface MedicalDisclaimerProps {
  compact?: boolean;
}

export function MedicalDisclaimer({ compact = false }: MedicalDisclaimerProps) {
  return (
    <Alert
      severity="info"
      variant="outlined"
      role="note"
      icon={
        <Box
          sx={{
            width: 34,
            height: 34,
            borderRadius: '10px',
            display: 'grid',
            placeItems: 'center',
            background: 'linear-gradient(135deg, #2563EB 0%, #0D9488 100%)',
            color: '#FFFFFF',
            boxShadow: '0 6px 14px -6px rgba(37, 99, 235, 0.45)',
            mt: 0.15,
          }}
        >
          <HealthAndSafetyOutlinedIcon sx={{ fontSize: 19 }} />
        </Box>
      }
      sx={{
        background: 'linear-gradient(135deg, #EAF3FF 0%, #F1F8FC 54%, #E6FAF2 100%)',
        borderColor: 'rgba(37, 99, 235, 0.26)',
        borderLeft: `4px solid ${DESIGN_TOKENS.colors.primaryBlue}`,
        color: DESIGN_TOKENS.colors.deepNavy,
        py: compact ? 1.25 : 1.75,
        px: compact ? 2 : 2.5,
        boxShadow: '0 8px 24px -14px rgba(15, 39, 66, 0.18)',
      }}
    >
      <AlertTitle sx={{ fontWeight: 700, color: DESIGN_TOKENS.colors.deepNavy, mb: 0.4 }}>
        Aviso de responsabilidad médica y privacidad
      </AlertTitle>
      <Stack spacing={0.5}>
        <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textPrimary }}>
          Sanova es un prototipo académico de carácter informativo y orientativo. Sus
          resultados no constituyen diagnósticos definitivos ni sustituyen la evaluación,
          criterio o tratamiento de un profesional de la salud.
        </Typography>
        {!compact && (
          <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary, fontWeight: 500 }}>
            Las imágenes y valores clínicos se procesan exclusivamente de manera temporal y
            no se almacenan en el navegador ni de forma permanente en la base de datos.
          </Typography>
        )}
      </Stack>
    </Alert>
  );
}
