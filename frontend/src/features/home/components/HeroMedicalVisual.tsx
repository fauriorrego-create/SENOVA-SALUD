import { Box, Chip, Stack, Typography } from '@mui/material';
import { DESIGN_TOKENS } from '../../../app/tokens';

export function HeroMedicalVisual() {
  return (
    <Box
      aria-label="Ilustración técnica de los módulos de análisis radiográfico y de laboratorio de Sanova"
      className="sanova-fade-in"
      sx={{
        position: 'relative',
        borderRadius: '26px',
        border: '1px solid rgba(56, 189, 248, 0.36)',
        background:
          'linear-gradient(155deg, rgba(15, 39, 66, 0.92) 0%, rgba(9, 26, 46, 0.98) 100%)',
        boxShadow:
          '0 30px 70px -22px rgba(2, 10, 24, 0.85), 0 0 40px -12px rgba(56, 189, 248, 0.22)',
        p: { xs: 2, sm: 2.75, lg: 3 },
        overflow: 'hidden',
        transition: 'transform 260ms ease, border-color 260ms ease, box-shadow 260ms ease',
        '&:hover': {
          transform: 'translateY(-4px)',
          borderColor: 'rgba(16, 185, 129, 0.48)',
          boxShadow:
            '0 34px 76px -22px rgba(2, 10, 24, 0.9), 0 0 48px -10px rgba(16, 185, 129, 0.25)',
        },
      }}
    >
      <Box
        aria-hidden="true"
        sx={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'radial-gradient(circle at 86% 14%, rgba(16, 185, 129, 0.26), transparent 44%), radial-gradient(circle at 12% 88%, rgba(56, 189, 248, 0.26), transparent 46%)',
          pointerEvents: 'none',
        }}
      />

      <Stack spacing={2} sx={{ position: 'relative', zIndex: 1 }}>
        <Stack
          direction="row"
          sx={{
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: 1,
            pb: 1.5,
            borderBottom: '1px solid rgba(56, 189, 248, 0.22)',
          }}
        >
          <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 10,
                height: 10,
                borderRadius: '50%',
                bgcolor: DESIGN_TOKENS.colors.emerald,
                boxShadow: '0 0 12px rgba(16, 185, 129, 0.9)',
                animation: 'sanovaPulseSoft 2.4s ease-in-out infinite',
              }}
            />
            <Typography
              variant="caption"
              sx={{ color: '#F1F5F9', fontWeight: 700, letterSpacing: '0.07em' }}
            >
              ENTORNO DE APOYO CLÍNICO · IA
            </Typography>
          </Stack>
          <Chip
            size="small"
            label="Visión artificial + Laboratorio"
            sx={{
              bgcolor: 'rgba(16, 185, 129, 0.18)',
              color: DESIGN_TOKENS.colors.softMint,
              border: '1px solid rgba(16, 185, 129, 0.42)',
              fontSize: '0.72rem',
            }}
          />
        </Stack>

        <Box
          sx={{
            display: 'grid',
            gridTemplateColumns: { xs: '1fr', sm: '1.14fr 0.86fr' },
            gap: 2,
          }}
        >
          {/* Radiograph schematic viewport */}
          <Box
            sx={{
              borderRadius: '18px',
              bgcolor: '#061224',
              border: '1px solid rgba(56, 189, 248, 0.34)',
              p: 1.75,
              display: 'flex',
              flexDirection: 'column',
              gap: 1.25,
              boxShadow: 'inset 0 0 28px rgba(37, 99, 235, 0.14)',
            }}
          >
            <Stack direction="row" sx={{ justifyContent: 'space-between', alignItems: 'center' }}>
              <Typography variant="caption" sx={{ color: '#E2E8F0', fontWeight: 700 }}>
                Imagenología · Rayos X
              </Typography>
              <Chip
                size="small"
                label="DenseNet-121"
                sx={{
                  height: 20,
                  fontSize: '0.67rem',
                  bgcolor: 'rgba(56, 189, 248, 0.16)',
                  color: DESIGN_TOKENS.colors.skyBlue,
                  border: '1px solid rgba(56, 189, 248, 0.32)',
                }}
              />
            </Stack>

            <Box
              component="svg"
              viewBox="0 0 260 190"
              fill="none"
              role="img"
              aria-label="Representación esquemática de análisis radiográfico"
              sx={{ width: '100%', height: 'auto', display: 'block' }}
            >
              <defs>
                <linearGradient id="scanSweepNew" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#38BDF8" stopOpacity="0" />
                  <stop offset="50%" stopColor="#10B981" stopOpacity="0.34" />
                  <stop offset="100%" stopColor="#38BDF8" stopOpacity="0" />
                </linearGradient>
                <linearGradient id="lungToneNew" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stopColor="#38BDF8" stopOpacity="0.46" />
                  <stop offset="100%" stopColor="#10B981" stopOpacity="0.22" />
                </linearGradient>
              </defs>

              <rect x="6" y="6" width="248" height="178" rx="12" fill="#0A1B34" stroke="#2563EB" strokeOpacity="0.6" />
              <path
                d="M65 14V176M130 14V176M195 14V176M14 55H246M14 95H246M14 135H246"
                stroke="#1E3A5F"
                strokeOpacity="0.65"
                strokeWidth="1"
              />
              <rect x="125" y="24" width="10" height="142" rx="5" fill="#475569" fillOpacity="0.78" />
              <path
                d="M116 40C92 42 66 64 58 98C52 124 58 148 74 154C92 160 112 148 117 132V40Z"
                fill="url(#lungToneNew)"
                stroke="#38BDF8"
                strokeOpacity="0.90"
                strokeWidth="1.75"
              />
              <path
                d="M144 40C168 42 194 64 202 98C208 124 202 148 186 154C168 160 148 148 143 132V40Z"
                fill="url(#lungToneNew)"
                stroke="#38BDF8"
                strokeOpacity="0.90"
                strokeWidth="1.75"
              />
              <path
                d="M68 72C86 64 104 64 116 68M62 96C84 88 102 88 116 92M64 120C84 114 102 114 116 118"
                stroke="#BAE6FD"
                strokeOpacity="0.52"
                strokeWidth="1.5"
                strokeLinecap="round"
              />
              <path
                d="M192 72C174 64 156 64 144 68M198 96C176 88 158 88 144 92M196 120C176 114 158 114 144 118"
                stroke="#BAE6FD"
                strokeOpacity="0.52"
                strokeWidth="1.5"
                strokeLinecap="round"
              />
              <g style={{ animation: 'sanovaScanLine 4.6s ease-in-out infinite' }}>
                <rect x="14" y="64" width="232" height="44" fill="url(#scanSweepNew)" />
                <line x1="14" y1="86" x2="246" y2="86" stroke="#10B981" strokeWidth="2" strokeDasharray="5 4" />
              </g>
              <path d="M22 34V22H34M238 34V22H226M22 156V168H34M238 156V168H226" stroke="#38BDF8" strokeWidth="2.4" strokeLinecap="round" />
            </Box>

            <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 0.75 }}>
              {['Neumonía', 'Neumotórax', 'Cardiomegalia', 'Derrame'].map((lbl) => (
                <Typography
                  key={lbl}
                  variant="caption"
                  sx={{
                    px: 1,
                    py: 0.3,
                    borderRadius: '7px',
                    bgcolor: 'rgba(37, 99, 235, 0.26)',
                    border: '1px solid rgba(56, 189, 248, 0.26)',
                    color: '#E0F2FE',
                    fontSize: '0.68rem',
                    fontWeight: 600,
                  }}
                >
                  {lbl}
                </Typography>
              ))}
            </Stack>
          </Box>

          {/* Clinical lab reference & population coverage schematic */}
          <Stack spacing={1.5}>
            <Box
              sx={{
                borderRadius: '18px',
                background: 'linear-gradient(160deg, rgba(13, 148, 136, 0.16) 0%, rgba(10, 28, 48, 0.90) 100%)',
                border: '1px solid rgba(16, 185, 129, 0.36)',
                p: 1.75,
                flexGrow: 1,
              }}
            >
              <Typography
                variant="caption"
                sx={{ color: DESIGN_TOKENS.colors.softMint, fontWeight: 700, display: 'block', mb: 1.5 }}
              >
                Laboratorio · Rangos por grupo etario
              </Typography>

              <Stack spacing={1.7}>
                {[
                  { label: 'Parámetro A', tone: '#10B981', markerLeft: '52%', state: 'En rango' },
                  { label: 'Parámetro B', tone: '#38BDF8', markerLeft: '38%', state: 'En rango' },
                  { label: 'Parámetro C', tone: '#FBBF24', markerLeft: '80%', state: 'Revisión' },
                ].map((bar) => (
                  <Box key={bar.label}>
                    <Stack direction="row" sx={{ justifyContent: 'space-between', mb: 0.55 }}>
                      <Typography variant="caption" sx={{ color: '#F1F5F9', fontWeight: 600 }}>
                        {bar.label}
                      </Typography>
                      <Typography variant="caption" sx={{ color: bar.tone, fontWeight: 700 }}>
                        {bar.state}
                      </Typography>
                    </Stack>
                    <Box
                      sx={{
                        position: 'relative',
                        height: 8,
                        borderRadius: 999,
                        bgcolor: 'rgba(148, 163, 184, 0.20)',
                        overflow: 'visible',
                      }}
                    >
                      <Box
                        sx={{
                          position: 'absolute',
                          left: '24%',
                          width: '52%',
                          top: 0,
                          bottom: 0,
                          borderRadius: 999,
                          background: 'linear-gradient(90deg, rgba(13, 148, 136, 0.50), rgba(16, 185, 129, 0.56))',
                        }}
                      />
                      <Box
                        sx={{
                          position: 'absolute',
                          left: bar.markerLeft,
                          top: '50%',
                          transform: 'translate(-50%, -50%)',
                          width: 13,
                          height: 13,
                          borderRadius: '50%',
                          bgcolor: bar.tone,
                          border: '2px solid #091A2E',
                          boxShadow: `0 0 12px ${bar.tone}`,
                        }}
                      />
                    </Box>
                  </Box>
                ))}
              </Stack>
            </Box>

            <Box
              sx={{
                borderRadius: '15px',
                background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.18) 0%, rgba(56, 189, 248, 0.12) 100%)',
                border: '1px solid rgba(16, 185, 129, 0.36)',
                p: 1.5,
              }}
            >
              <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.softMint, fontWeight: 700, display: 'block' }}>
                Representación conceptual
              </Typography>
              <Typography variant="caption" sx={{ color: 'rgba(226, 232, 240, 0.88)' }}>
                Ilustración de interfaz sin datos de pacientes ni resultados médicos reales.
              </Typography>
            </Box>
          </Stack>
        </Box>
      </Stack>
    </Box>
  );
}
