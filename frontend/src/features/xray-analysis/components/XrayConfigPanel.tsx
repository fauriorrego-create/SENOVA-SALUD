import {
  Alert,
  Box,
  Button,
  Chip,
  Divider,
  FormControl,
  FormHelperText,
  Grid,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  TextField,
  Tooltip,
  Typography,
} from '@mui/material';
import PsychologyOutlinedIcon from '@mui/icons-material/PsychologyOutlined';
import CleaningServicesOutlinedIcon from '@mui/icons-material/CleaningServicesOutlined';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import InsertDriveFileOutlinedIcon from '@mui/icons-material/InsertDriveFileOutlined';
import GroupsOutlinedIcon from '@mui/icons-material/GroupsOutlined';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import TuneRoundedIcon from '@mui/icons-material/TuneRounded';
import MedicalInformationOutlinedIcon from '@mui/icons-material/MedicalInformationOutlined';
import CollectionsOutlinedIcon from '@mui/icons-material/CollectionsOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { formatDimensions, formatFileSize } from '../../../shared/utils/formatters';
import type {
  AgeUnit,
  AgeValidationResult,
  PopulationProfile,
} from '../../../shared/utils/populationGroup';
import type {
  XrayFileMetadata,
  XrayTypeItem,
  XrayWorkspaceStatus,
} from '../types/xray.types';

interface XrayConfigPanelProps {
  status: XrayWorkspaceStatus;
  xrayTypes: XrayTypeItem[];
  selectedXrayType?: XrayTypeItem | null;
  catalogLoading: boolean;
  catalogUnavailableMessage: string | null;
  selectedTypeId: string;
  onSelectType: (value: string) => void;
  ageValueRaw?: string;
  ageUnit?: AgeUnit;
  ageValidation?: AgeValidationResult;
  populationProfile?: PopulationProfile | null;
  onChangeAgeValue?: (value: string) => void;
  onChangeAgeUnit?: (unit: AgeUnit) => void;
  fileMetadata: XrayFileMetadata | null;
  isAnalysisServiceReady: boolean;
  isModelOperational: boolean;
  isPopulationSupportedForAi?: boolean;
  loadingDemoSample?: string | null;
  onLoadDemoSample?: (samplePath: string, filename: string) => void;
  onAnalyze: () => void;
  onClear: () => void;
  onNewAnalysis: () => void;
}

const STATUS_META: Record<
  XrayWorkspaceStatus,
  { label: string; color: 'default' | 'primary' | 'secondary' | 'success' | 'warning' | 'error' }
> = {
  idle: { label: 'Esperando archivo', color: 'default' },
  validating: { label: 'Validando imagen', color: 'primary' },
  file_selected: { label: 'Archivo seleccionado', color: 'secondary' },
  processing: { label: 'Procesando análisis', color: 'primary' },
  completed: { label: 'Análisis completado', color: 'success' },
  error: { label: 'Error de validación o proceso', color: 'error' },
  service_unavailable: { label: 'Servicio no disponible', color: 'warning' },
};

export function XrayConfigPanel({
  status,
  xrayTypes,
  selectedXrayType = null,
  catalogLoading,
  catalogUnavailableMessage,
  selectedTypeId,
  onSelectType,
  ageValueRaw = '',
  ageUnit = 'years',
  ageValidation = {},
  populationProfile = null,
  onChangeAgeValue,
  onChangeAgeUnit,
  fileMetadata,
  isAnalysisServiceReady,
  isModelOperational,
  isPopulationSupportedForAi = true,
  loadingDemoSample = null,
  onLoadDemoSample,
  onAnalyze,
  onClear,
  onNewAnalysis,
}: XrayConfigPanelProps) {
  const statusInfo = STATUS_META[status];
  const isBusy = status === 'validating' || status === 'processing';
  const canSubmit =
    Boolean(fileMetadata) &&
    Boolean(selectedTypeId) &&
    isAnalysisServiceReady &&
    isPopulationSupportedForAi &&
    !ageValidation.error &&
    !isBusy;

  return (
    <Paper
      variant="outlined"
      sx={{
        overflow: 'hidden',
        background: DESIGN_TOKENS.gradients.cardBlueSurface,
        borderColor: 'rgba(37, 99, 235, 0.24)',
        boxShadow: DESIGN_TOKENS.shadows.card,
      }}
    >
      {/* Panel header band */}
      <Box
        sx={{
          px: 3,
          py: 2,
          background: 'linear-gradient(135deg, #0F2742 0%, #1B426F 100%)',
          color: '#FFFFFF',
          borderBottom: '3px solid #38BDF8',
        }}
      >
        <Stack
          direction="row"
          sx={{ alignItems: 'center', justifyContent: 'space-between', gap: 1, flexWrap: 'wrap' }}
        >
          <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 34,
                height: 34,
                borderRadius: '10px',
                display: 'grid',
                placeItems: 'center',
                bgcolor: 'rgba(56, 189, 248, 0.18)',
                border: '1px solid rgba(56, 189, 248, 0.34)',
                color: DESIGN_TOKENS.colors.skyBlue,
              }}
            >
              <TuneRoundedIcon fontSize="small" />
            </Box>
            <Typography variant="h6" component="h2" sx={{ color: '#FFFFFF', fontSize: '1.08rem' }}>
              Configuración del análisis
            </Typography>
          </Stack>
          <Chip
            label={statusInfo.label}
            color={statusInfo.color}
            size="small"
            sx={{ fontWeight: 700 }}
          />
        </Stack>
      </Box>

      <Stack spacing={2.5} sx={{ p: 3 }}>
        {/* Age & auto-detected population group */}
        <Box
          sx={{
            p: 2.25,
            borderRadius: '15px',
            background: 'linear-gradient(145deg, #EAF3FF 0%, #F4F9FF 100%)',
            border: '1px solid rgba(37, 99, 235, 0.22)',
          }}
        >
          <Stack spacing={1.5}>
            <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 0.75 }}>
              <Stack direction="row" spacing={0.85} sx={{ alignItems: 'center' }}>
                <Box
                  sx={{
                    width: 28,
                    height: 28,
                    borderRadius: '8px',
                    display: 'grid',
                    placeItems: 'center',
                    bgcolor: 'rgba(37, 99, 235, 0.14)',
                    color: DESIGN_TOKENS.colors.primaryBlue,
                  }}
                >
                  <GroupsOutlinedIcon sx={{ fontSize: 17 }} />
                </Box>
                <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                  Edad y grupo poblacional
                </Typography>
                <Tooltip title="La edad temporal clasifica automáticamente el grupo poblacional y verifica si DenseNet-121 tiene respaldo clínico. Nunca se almacena.">
                  <InfoOutlinedIcon sx={{ fontSize: 16, color: DESIGN_TOKENS.colors.primaryBlue, cursor: 'help' }} />
                </Tooltip>
              </Stack>

              {populationProfile && (
                <Chip
                  size="small"
                  label={populationProfile.shortLabel}
                  sx={{
                    bgcolor: populationProfile.supportsXrayAi
                      ? DESIGN_TOKENS.colors.softMint
                      : DESIGN_TOKENS.colors.warningSoft,
                    color: populationProfile.supportsXrayAi
                      ? DESIGN_TOKENS.colors.emeraldDark
                      : DESIGN_TOKENS.colors.warning,
                    border: `1px solid ${
                      populationProfile.supportsXrayAi
                        ? 'rgba(16, 185, 129, 0.36)'
                        : 'rgba(180, 83, 9, 0.32)'
                    }`,
                    fontWeight: 700,
                    fontSize: '0.73rem',
                  }}
                />
              )}
            </Stack>

            <Grid container spacing={1.25}>
              <Grid size={{ xs: 6 }}>
                <TextField
                  id="xray-age-value"
                  size="small"
                  label="Edad (temporal)"
                  placeholder="Ej. 52"
                  value={ageValueRaw}
                  onChange={(e) => onChangeAgeValue?.(e.target.value)}
                  error={Boolean(ageValidation.error)}
                  disabled={isBusy}
                  fullWidth
                  slotProps={{
                    htmlInput: {
                      inputMode: 'numeric',
                      'aria-label': 'Edad del paciente para radiografía',
                    },
                  }}
                />
              </Grid>
              <Grid size={{ xs: 6 }}>
                <FormControl fullWidth size="small" disabled={isBusy}>
                  <InputLabel id="xray-age-unit-label">Unidad</InputLabel>
                  <Select
                    labelId="xray-age-unit-label"
                    id="xray-age-unit"
                    name="xrayAgeUnit"
                    value={ageUnit}
                    label="Unidad"
                    onChange={(e) => onChangeAgeUnit?.(e.target.value as AgeUnit)}
                  >
                    <MenuItem value="days">Días</MenuItem>
                    <MenuItem value="months">Meses</MenuItem>
                    <MenuItem value="years">Años</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
            </Grid>

            <Typography
              variant="caption"
              sx={{
                color: ageValidation.error
                  ? DESIGN_TOKENS.colors.error
                  : DESIGN_TOKENS.colors.textSecondary,
                fontWeight: ageValidation.error ? 600 : 500,
              }}
            >
              {ageValidation.error
                ? ageValidation.error
                : populationProfile
                  ? `Grupo detectado: ${populationProfile.label}.`
                  : 'Opcional · Permite distinguir estudios neonatales, pediátricos y adultos.'}
            </Typography>
          </Stack>
        </Box>

        {/* Study type selector block */}
        <Box
          sx={{
            p: 2.25,
            borderRadius: '15px',
            bgcolor: '#FFFFFF',
            border: `1px solid ${DESIGN_TOKENS.colors.border}`,
          }}
        >
          <Stack spacing={1.35}>
            <Stack direction="row" spacing={0.85} sx={{ alignItems: 'center' }}>
              <MedicalInformationOutlinedIcon sx={{ fontSize: 18, color: DESIGN_TOKENS.colors.medicalTeal }} />
              <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                Tipo de estudio radiográfico
              </Typography>
            </Stack>

            <FormControl fullWidth disabled={catalogLoading || xrayTypes.length === 0 || isBusy}>
              <InputLabel id="xray-type-select-label">Tipo de radiografía</InputLabel>
              <Select
                labelId="xray-type-select-label"
                id="xray-type-select"
                name="xrayTypeId"
                value={selectedTypeId}
                label="Tipo de radiografía"
                onChange={(event) => onSelectType(event.target.value)}
              >
                {xrayTypes.map((item) => (
                  <MenuItem key={item.id} value={String(item.id)}>
                    {item.name}
                  </MenuItem>
                ))}
              </Select>
              <FormHelperText>
                {catalogLoading
                  ? 'Consultando tipos de radiografías admitidos...'
                  : selectedXrayType?.populationScopeNote
                    ? selectedXrayType.populationScopeNote
                    : xrayTypes.length > 0
                      ? 'Seleccione el tipo de estudio correspondiente a la imagen y población.'
                      : catalogUnavailableMessage ||
                        'Los tipos de radiografía se habilitarán cuando el catálogo esté disponible en el servidor.'}
              </FormHelperText>
            </FormControl>
          </Stack>
        </Box>

        {!isPopulationSupportedForAi && (
          <Alert severity="info" variant="outlined">
            <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textPrimary }}>
              <strong>Solo visualización clínica para esta población:</strong> el modelo preentrenado
              TorchXRayVision DenseNet-121 cuenta con respaldo en cohortes adultas y adultos mayores
              (≥ 18 años) y no existe un modelo pediátrico/neonatal abierto validado integrado. Puede
              cargar e inspeccionar la radiografía en el visor con zoom y desplazamiento sin ejecutar
              inferencia automatizada.
            </Typography>
          </Alert>
        )}

        <Divider />

        {/* File info + Public demo samples */}
        <Stack spacing={1.5}>
          <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
            Información del archivo
          </Typography>

          {fileMetadata ? (
            <Box
              sx={{
                p: 2,
                borderRadius: '14px',
                background: 'linear-gradient(145deg, #ECFDF5 0%, #F4F9FF 100%)',
                border: '1px solid rgba(13, 148, 136, 0.26)',
              }}
            >
              <Stack spacing={1.1}>
                <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                  <Box
                    sx={{
                      width: 28,
                      height: 28,
                      borderRadius: '8px',
                      display: 'grid',
                      placeItems: 'center',
                      bgcolor: 'rgba(13, 148, 136, 0.14)',
                      color: DESIGN_TOKENS.colors.medicalTeal,
                    }}
                  >
                    <InsertDriveFileOutlinedIcon sx={{ fontSize: 17 }} />
                  </Box>
                  <Typography
                    variant="body2"
                    sx={{ fontWeight: 700, color: DESIGN_TOKENS.colors.deepNavy, wordBreak: 'break-all' }}
                  >
                    {fileMetadata.name}
                  </Typography>
                </Stack>
                <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 0.75 }}>
                  <Chip
                    size="small"
                    label={`Tamaño: ${formatFileSize(fileMetadata.sizeBytes)}`}
                    sx={{ bgcolor: '#FFFFFF', border: `1px solid ${DESIGN_TOKENS.colors.border}`, fontSize: '0.72rem' }}
                  />
                  <Chip
                    size="small"
                    label={`Dimensiones: ${formatDimensions(fileMetadata.width, fileMetadata.height)}`}
                    sx={{ bgcolor: '#FFFFFF', border: `1px solid ${DESIGN_TOKENS.colors.border}`, fontSize: '0.72rem' }}
                  />
                  <Chip
                    size="small"
                    label={`Formato: ${(
                      fileMetadata.mimeType.replace(/^image\//i, '') ||
                      fileMetadata.name.split('.').pop() ||
                      'IMAGEN'
                    ).toUpperCase()}`}
                    sx={{ bgcolor: DESIGN_TOKENS.colors.skyBlueSoft, color: DESIGN_TOKENS.colors.primaryBlue, fontSize: '0.72rem' }}
                  />
                </Stack>
              </Stack>
            </Box>
          ) : (
            <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
              Ninguna imagen cargada todavía. Arrastre un archivo JPG o PNG para inspeccionarlo en
              el visor.
            </Typography>
          )}

          {onLoadDemoSample && (
            <Box
              sx={{
                p: 2,
                borderRadius: '14px',
                background: 'linear-gradient(145deg, #E6F0FE 0%, #ECF6FF 100%)',
                border: '1px solid rgba(37, 99, 235, 0.26)',
              }}
            >
              <Stack spacing={1.1}>
                <Stack direction="row" spacing={0.75} sx={{ alignItems: 'center' }}>
                  <CollectionsOutlinedIcon sx={{ fontSize: 17, color: DESIGN_TOKENS.colors.primaryBlue }} />
                  <Typography
                    variant="caption"
                    sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}
                  >
                    Muestras públicas de demostración (NIH / TorchXRayVision · adultos)
                  </Typography>
                </Stack>
                <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 1 }}>
                  <Button
                    size="small"
                    variant="outlined"
                    color="primary"
                    disabled={isBusy || Boolean(loadingDemoSample)}
                    onClick={() =>
                      onLoadDemoSample('/demo-xrays/sample_chest_xray_01.png', 'sample_chest_xray_01.png')
                    }
                    sx={{ bgcolor: '#FFFFFF', borderColor: 'rgba(37, 99, 235, 0.36)' }}
                  >
                    {loadingDemoSample === 'sample_chest_xray_01.png'
                      ? 'Cargando...'
                      : 'Tórax PA #1'}
                  </Button>
                  <Button
                    size="small"
                    variant="outlined"
                    color="primary"
                    disabled={isBusy || Boolean(loadingDemoSample)}
                    onClick={() =>
                      onLoadDemoSample('/demo-xrays/sample_chest_xray_02.png', 'sample_chest_xray_02.png')
                    }
                    sx={{ bgcolor: '#FFFFFF', borderColor: 'rgba(37, 99, 235, 0.36)' }}
                  >
                    {loadingDemoSample === 'sample_chest_xray_02.png'
                      ? 'Cargando...'
                      : 'Tórax PA #2'}
                  </Button>
                </Stack>
                <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                  Imágenes públicas académicas (CC0 / Apache-2.0) sin datos personales.
                </Typography>
              </Stack>
            </Box>
          )}
        </Stack>

        {/* Model readiness strip */}
        <Box
          sx={{
            px: 1.75,
            py: 1.25,
            borderRadius: '12px',
            bgcolor: '#FFFFFF',
            border: `1px solid ${DESIGN_TOKENS.colors.border}`,
          }}
        >
          <Stack direction="row" sx={{ justifyContent: 'space-between', alignItems: 'center', gap: 1 }}>
            <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
              Modelo radiográfico
            </Typography>
            <Chip
              size="small"
              label={
                !isPopulationSupportedForAi
                  ? 'Solo visor (población sin modelo)'
                  : isModelOperational
                    ? 'Modelo activo (adultos ≥ 18)'
                    : 'Pendiente de carga'
              }
              sx={{
                bgcolor: !isPopulationSupportedForAi
                  ? DESIGN_TOKENS.colors.warningSoft
                  : isModelOperational
                    ? DESIGN_TOKENS.colors.softMint
                    : DESIGN_TOKENS.colors.background,
                color: !isPopulationSupportedForAi
                  ? DESIGN_TOKENS.colors.warning
                  : isModelOperational
                    ? DESIGN_TOKENS.colors.emeraldDark
                    : DESIGN_TOKENS.colors.textSecondary,
                border: `1px solid ${
                  !isPopulationSupportedForAi
                    ? 'rgba(180, 83, 9, 0.30)'
                    : isModelOperational
                      ? 'rgba(16, 185, 129, 0.36)'
                      : DESIGN_TOKENS.colors.border
                }`,
                fontSize: '0.72rem',
              }}
            />
          </Stack>
        </Box>

        {/* Action hierarchy */}
        <Stack spacing={1.25}>
          <Button
            variant="contained"
            color="primary"
            size="large"
            fullWidth
            startIcon={<PsychologyOutlinedIcon />}
            onClick={onAnalyze}
            disabled={!canSubmit}
            sx={{ py: 1.35 }}
          >
            {status === 'processing'
              ? 'Analizando radiografía...'
              : !isPopulationSupportedForAi
                ? 'Inferencia no disponible para esta población'
                : 'Analizar radiografía'}
          </Button>

          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.25}>
            <Button
              variant="outlined"
              color="inherit"
              fullWidth
              startIcon={<CleaningServicesOutlinedIcon />}
              onClick={onClear}
              disabled={!fileMetadata || isBusy}
              sx={{ borderColor: DESIGN_TOKENS.colors.borderStrong, color: DESIGN_TOKENS.colors.textSecondary }}
            >
              Limpiar
            </Button>
            <Button
              variant="outlined"
              color="secondary"
              fullWidth
              startIcon={<RefreshRoundedIcon />}
              onClick={onNewAnalysis}
              disabled={(!fileMetadata && !selectedTypeId && !ageValueRaw) || isBusy}
            >
              Nuevo análisis
            </Button>
          </Stack>
        </Stack>
      </Stack>
    </Paper>
  );
}
