import { Box, Container, Grid, Paper, Stack, Typography } from '@mui/material';
import ShieldOutlinedIcon from '@mui/icons-material/ShieldOutlined';
import DeleteSweepOutlinedIcon from '@mui/icons-material/DeleteSweepOutlined';
import MedicalServicesOutlinedIcon from '@mui/icons-material/MedicalServicesOutlined';
import RuleOutlinedIcon from '@mui/icons-material/RuleOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { SectionHeader } from '../../../shared/components/SectionHeader';
import { MedicalDisclaimer } from '../../../shared/components/MedicalDisclaimer';

const SAFEGUARDS = [
  {
    title: 'Protección de la información',
    description:
      'Las entradas se validan en formato, firma binaria, tamaño e integridad antes del procesamiento, y los artefactos de IA se verifican mediante hash SHA-256.',
    icon: <ShieldOutlinedIcon />,
    color: DESIGN_TOKENS.colors.emeraldDark,
    iconBg: 'linear-gradient(135deg, #059669 0%, #10B981 100%)',
    cardBg: 'linear-gradient(145deg, #FFFFFF 0%, #EBFDF5 100%)',
    border: 'rgba(16, 185, 129, 0.28)',
  },
  {
    title: 'Procesamiento temporal sin almacenamiento',
    description:
      'No se guarda ningún dato médico personal, edad ni radiografía en base de datos, registros técnicos ni almacenamiento persistente del navegador.',
    icon: <DeleteSweepOutlinedIcon />,
    color: DESIGN_TOKENS.colors.primaryBlue,
    iconBg: 'linear-gradient(135deg, #2563EB 0%, #38BDF8 100%)',
    cardBg: 'linear-gradient(145deg, #FFFFFF 0%, #EEF6FF 100%)',
    border: 'rgba(37, 99, 235, 0.24)',
  },
  {
    title: 'Responsabilidad médica explícita',
    description:
      'Sanova entrega orientación académica e informativa. No emite diagnósticos médicos definitivos, prescripciones ni reemplaza la valoración de un profesional de la salud.',
    icon: <MedicalServicesOutlinedIcon />,
    color: DESIGN_TOKENS.colors.medicalTeal,
    iconBg: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
    cardBg: 'linear-gradient(145deg, #FFFFFF 0%, #EAFAF6 100%)',
    border: 'rgba(13, 148, 136, 0.26)',
  },
  {
    title: 'Transparencia en alcance poblacional',
    description:
      'Cuando un modelo o referencia no cubre una población específica (p. ej. radiografías pediátricas/neonatales o ML fuera de 18–80 años), Sanova lo informa abiertamente sin extrapolar.',
    icon: <RuleOutlinedIcon />,
    color: '#0284C7',
    iconBg: 'linear-gradient(135deg, #0F2742 0%, #0284C7 100%)',
    cardBg: 'linear-gradient(145deg, #FFFFFF 0%, #E9F5FE 100%)',
    border: 'rgba(56, 189, 248, 0.30)',
  },
] as const;

export function SecurityPrivacySection() {
  return (
    <Box
      component="section"
      sx={{
        py: { xs: 7, md: 9.5 },
        background: DESIGN_TOKENS.gradients.canvasMintWash,
        borderTop: '1px solid rgba(13, 148, 136, 0.14)',
        borderBottom: '1px solid rgba(37, 99, 235, 0.12)',
      }}
    >
      <Container maxWidth="xl">
        <Stack spacing={4.5}>
          <SectionHeader
            eyebrow="Seguridad, privacidad y ética clínica"
            title="Diseñada con responsabilidad desde la arquitectura"
            subtitle="El manejo temporal de datos sensibles y la claridad sobre los límites de cada modelo guían toda la experiencia."
            tone="teal"
          />

          <Grid container spacing={2.75}>
            {SAFEGUARDS.map((item) => (
              <Grid key={item.title} size={{ xs: 12, sm: 6 }}>
                <Paper
                  variant="outlined"
                  sx={{
                    p: 3.25,
                    height: '100%',
                    background: item.cardBg,
                    borderColor: item.border,
                    borderLeft: `4px solid ${item.color}`,
                    boxShadow: DESIGN_TOKENS.shadows.card,
                    transition: 'border-color 220ms ease, transform 220ms ease, box-shadow 220ms ease',
                    '&:hover': {
                      borderColor: item.color,
                      transform: 'translateY(-3px)',
                      boxShadow: DESIGN_TOKENS.shadows.cardHover,
                    },
                  }}
                >
                  <Stack direction="row" spacing={2.25} sx={{ alignItems: 'flex-start' }}>
                    <Box
                      sx={{
                        width: 48,
                        height: 48,
                        borderRadius: '14px',
                        display: 'grid',
                        placeItems: 'center',
                        background: item.iconBg,
                        color: '#FFFFFF',
                        boxShadow: '0 8px 18px -8px rgba(15, 39, 66, 0.32)',
                        flexShrink: 0,
                      }}
                    >
                      {item.icon}
                    </Box>
                    <Stack spacing={0.75}>
                      <Typography variant="h6" component="h3" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontSize: '1.08rem' }}>
                        {item.title}
                      </Typography>
                      <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                        {item.description}
                      </Typography>
                    </Stack>
                  </Stack>
                </Paper>
              </Grid>
            ))}
          </Grid>

          <MedicalDisclaimer />
        </Stack>
      </Container>
    </Box>
  );
}
