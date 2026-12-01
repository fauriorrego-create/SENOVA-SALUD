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
import ScienceOutlinedIcon from '@mui/icons-material/ScienceOutlined';
import CleaningServicesOutlinedIcon from '@mui/icons-material/CleaningServicesOutlined';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import GroupsOutlinedIcon from '@mui/icons-material/GroupsOutlined';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import AssignmentOutlinedIcon from '@mui/icons-material/AssignmentOutlined';
import CheckCircleOutlineRoundedIcon from '@mui/icons-material/CheckCircleOutlineRounded';
import WarningAmberRoundedIcon from '@mui/icons-material/WarningAmberRounded';
import { DESIGN_TOKENS } from '../../../app/tokens';
import type { AgeUnit, PopulationProfile } from '../../../shared/utils/populationGroup';
import { getApplicableReferenceRange } from '../validation/labValidation';
import type {
  LabFieldValidation,
  LabParameterInputValue,
  LabTestDetail,
} from '../types/lab.types';

interface LabDynamicFormProps {
  testDetail: LabTestDetail;
  selectedContext: string;
  onSelectContext: (context: string) => void;
  ageYearsRaw?: string;
  ageUnit?: AgeUnit;
  ageTouched?: boolean;
  ageValidation?: LabFieldValidation & { profile?: PopulationProfile };
  onChangeAgeYears?: (value: string) => void;
  onChangeAgeUnit?: (unit: AgeUnit) => void;
  inputs: Record<number, LabParameterInputValue>;
  touchedFields: Record<number, boolean>;
  submitAttempted: boolean;
  contextError: string | null;
  fieldValidations: Record<number, LabFieldValidation>;
  isFormValid: boolean;
  isServiceAvailable: boolean;
  isSubmitting: boolean;
  onChangeValue: (parameterId: number, value: string) => void;
  onChangeUnit: (parameterId: number, unit: string) => void;
  onSubmit: () => void;
  onClearForm: () => void;
  onNewAnalysis: () => void;
}

export function LabDynamicForm({
  testDetail,
  selectedContext,
  onSelectContext,
  ageYearsRaw = '',
  ageUnit = 'years',
  ageTouched = false,
  ageValidation = {},
  onChangeAgeYears,
  onChangeAgeUnit,
  inputs,
  touchedFields,
  submitAttempted,
  contextError,
  fieldValidations,
  isFormValid,
  isServiceAvailable,
  isSubmitting,
  onChangeValue,
  onChangeUnit,
  onSubmit,
  onClearForm,
  onNewAnalysis,
}: LabDynamicFormProps) {
  const detectedProfile = ageValidation.profile;

  return (
    <Paper
      component="form"
      noValidate
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit();
      }}
      variant="outlined"
      sx={{
        overflow: 'hidden',
        background: DESIGN_TOKENS.gradients.cardTealSurface,
        borderColor: 'rgba(13, 148, 136, 0.24)',
        boxShadow: DESIGN_TOKENS.shadows.card,
      }}
    >
      {/* Form header strip */}
      <Box
        sx={{
          px: { xs: 2.5, sm: 3 },
          py: 2.1,
          background: 'linear-gradient(135deg, #0F2742 0%, #123D54 62%, #0D625A 100%)',
          color: '#FFFFFF',
          borderBottom: '3px solid #38BDF8',
        }}
      >
        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          spacing={1.25}
          sx={{ justifyContent: 'space-between', alignItems: { xs: 'flex-start', sm: 'center' } }}
        >
          <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 36,
                height: 36,
                borderRadius: '10px',
                display: 'grid',
                placeItems: 'center',
                bgcolor: 'rgba(56, 189, 248, 0.18)',
                border: '1px solid rgba(56, 189, 248, 0.36)',
                color: DESIGN_TOKENS.colors.skyBlue,
                flexShrink: 0,
              }}
            >
              <AssignmentOutlinedIcon fontSize="small" />
            </Box>
            <Box>
              <Typography variant="h6" component="h2" sx={{ color: '#FFFFFF', fontSize: '1.08rem', lineHeight: 1.25 }}>
                2. Ingrese los resultados — {testDetail.name}
              </Typography>
              <Typography variant="caption" sx={{ color: 'rgba(226, 232, 240, 0.86)' }}>
                Indique la edad en días, meses o años para detectar el grupo poblacional, verifique el
                contexto de referencia y complete los parámetros.
              </Typography>
            </Box>
          </Stack>
          <Chip
            label={`${testDetail.parameters.length} parámetros`}
            size="small"
            sx={{
              bgcolor: 'rgba(209, 250, 229, 0.18)',
              color: DESIGN_TOKENS.colors.softMint,
              border: '1px solid rgba(209, 250, 229, 0.36)',
              fontWeight: 700,
              flexShrink: 0,
            }}
          />
        </Stack>
      </Box>

      <Stack spacing={3} sx={{ p: { xs: 2.5, sm: 3 } }}>
        {/* Population & Age context block */}
        {testDetail.contexts.length > 0 && (
          <Box
            sx={{
              p: 2.5,
              borderRadius: '16px',
              background: 'linear-gradient(135deg, #E2F8F0 0%, #EFF7FD 100%)',
              border: '1.5px solid rgba(13, 148, 136, 0.28)',
              boxShadow: 'inset 0 1px 0 rgba(255, 255, 255, 0.8)',
            }}
          >
            <Stack spacing={2}>
              <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 1 }}>
                <Stack direction="row" spacing={0.85} sx={{ alignItems: 'center' }}>
                  <Box
                    sx={{
                      width: 30,
                      height: 30,
                      borderRadius: '9px',
                      display: 'grid',
                      placeItems: 'center',
                      background: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
                      color: '#FFFFFF',
                    }}
                  >
                    <GroupsOutlinedIcon sx={{ fontSize: 17 }} />
                  </Box>
                  <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                    Grupo poblacional y contexto clínico
                  </Typography>
                  <Tooltip title="Al ingresar la edad temporal, Sanova identifica automáticamente el grupo poblacional y ajusta el contexto de referencia sugerido. La edad nunca se almacena.">
                    <InfoOutlinedIcon sx={{ fontSize: 16, color: DESIGN_TOKENS.colors.medicalTeal, cursor: 'help' }} />
                  </Tooltip>
                </Stack>
                {detectedProfile && (
                  <Chip
                    size="small"
                    icon={<CheckCircleOutlineRoundedIcon sx={{ fontSize: '0.95rem !important', color: '#FFFFFF !important' }} />}
                    label={`Grupo detectado: ${detectedProfile.label}`}
                    sx={{
                      background: 'linear-gradient(135deg, #0D9488 0%, #10B981 100%)',
                      color: '#FFFFFF',
                      fontWeight: 700,
                      boxShadow: '0 6px 14px -8px rgba(13, 148, 136, 0.55)',
                    }}
                  />
                )}
              </Stack>

              <Grid container spacing={2}>
                {testDetail.supportsAgeContext && (
                  <>
                    <Grid size={{ xs: 6, sm: 3.5 }}>
                      <TextField
                        id="lab-age-years"
                        label={
                          ageUnit === 'days'
                            ? 'Edad (días)'
                            : ageUnit === 'months'
                              ? 'Edad (meses)'
                              : 'Edad (años)'
                        }
                        placeholder={
                          ageUnit === 'days' ? 'Ej. 14' : ageUnit === 'months' ? 'Ej. 8' : 'Ej. 35'
                        }
                        value={ageYearsRaw}
                        onChange={(event) => onChangeAgeYears?.(event.target.value)}
                        error={Boolean(ageValidation.error && (ageTouched || submitAttempted))}
                        helperText={
                          ageValidation.error && (ageTouched || submitAttempted)
                            ? ageValidation.error
                            : ageValidation.advisory || 'Dato temporal opcional.'
                        }
                        fullWidth
                        size="small"
                        disabled={isSubmitting}
                        slotProps={{
                          htmlInput: {
                            inputMode: 'numeric',
                            'aria-label': 'Edad temporal del paciente',
                          },
                        }}
                      />
                    </Grid>
                    <Grid size={{ xs: 6, sm: 3 }}>
                      <FormControl fullWidth size="small" disabled={isSubmitting}>
                        <InputLabel id="lab-age-unit-label">Unidad edad</InputLabel>
                        <Select
                          labelId="lab-age-unit-label"
                          id="lab-age-unit-select"
                          name="labAgeUnit"
                          value={ageUnit}
                          label="Unidad edad"
                          onChange={(event) => onChangeAgeUnit?.(event.target.value as AgeUnit)}
                        >
                          <MenuItem value="days">Días</MenuItem>
                          <MenuItem value="months">Meses</MenuItem>
                          <MenuItem value="years">Años</MenuItem>
                        </Select>
                      </FormControl>
                    </Grid>
                  </>
                )}

                <Grid size={{ xs: 12, sm: testDetail.supportsAgeContext ? 5.5 : 12 }}>
                  <FormControl
                    fullWidth
                    size="small"
                    error={Boolean(submitAttempted && contextError)}
                    disabled={isSubmitting}
                  >
                    <InputLabel id="lab-context-label">Contexto de referencia</InputLabel>
                    <Select
                      labelId="lab-context-label"
                      id="lab-context-select"
                      name="labContext"
                      value={selectedContext}
                      label="Contexto de referencia"
                      onChange={(event) => onSelectContext(event.target.value)}
                    >
                      {testDetail.contexts.map((context) => (
                        <MenuItem key={context} value={context}>
                          {context}
                        </MenuItem>
                      ))}
                    </Select>
                    <FormHelperText>
                      {submitAttempted && contextError
                        ? contextError
                        : 'Ajustado automáticamente por edad o seleccionable manualmente.'}
                    </FormHelperText>
                  </FormControl>
                </Grid>
              </Grid>
            </Stack>
          </Box>
        )}

        <Divider />

        {/* Dynamic Parameter Inputs */}
        <Stack spacing={2}>
          {testDetail.parameters.map((parameter) => {
            const currentInput = inputs[parameter.id] ?? { rawValue: '', unit: parameter.unit };
            const fieldCheck = fieldValidations[parameter.id] ?? {};
            const showError = Boolean(
              fieldCheck.error && (touchedFields[parameter.id] || submitAttempted)
            );
            const isValidInRange =
              !showError && fieldCheck.numericValue !== undefined && !fieldCheck.advisory;
            const hasAdvisory =
              !showError && fieldCheck.numericValue !== undefined && Boolean(fieldCheck.advisory);
            const activeRange = getApplicableReferenceRange(parameter, selectedContext);
            const allowedUnits =
              parameter.allowedUnits && parameter.allowedUnits.length > 0
                ? parameter.allowedUnits
                : [parameter.unit];

            const leftAccent = showError
              ? DESIGN_TOKENS.colors.error
              : isValidInRange
                ? DESIGN_TOKENS.colors.emerald
                : hasAdvisory
                  ? DESIGN_TOKENS.colors.warning
                  : DESIGN_TOKENS.colors.skyBlue;

            const cardBg = showError
              ? 'linear-gradient(145deg, #FFF7F7 0%, #FFFFFF 100%)'
              : isValidInRange
                ? 'linear-gradient(145deg, #EEFCF5 0%, #FFFFFF 100%)'
                : hasAdvisory
                  ? 'linear-gradient(145deg, #FFFDF2 0%, #FFFFFF 100%)'
                  : 'linear-gradient(145deg, #F3F8FD 0%, #FFFFFF 100%)';

            return (
              <Box
                key={parameter.id}
                sx={{
                  p: 2.25,
                  borderRadius: '15px',
                  background: cardBg,
                  border: `1px solid ${
                    showError
                      ? 'rgba(220, 38, 38, 0.36)'
                      : isValidInRange
                        ? 'rgba(16, 185, 129, 0.38)'
                        : hasAdvisory
                          ? 'rgba(180, 83, 9, 0.30)'
                          : 'rgba(37, 99, 235, 0.16)'
                  }`,
                  borderLeft: `4px solid ${leftAccent}`,
                  boxShadow: '0 4px 14px -10px rgba(15, 39, 66, 0.14)',
                  transition: 'all 200ms ease',
                  '&:hover': {
                    boxShadow: '0 8px 20px -12px rgba(15, 39, 66, 0.22)',
                  },
                }}
              >
                <Stack spacing={1.5}>
                  <Stack
                    direction={{ xs: 'column', sm: 'row' }}
                    spacing={1}
                    sx={{ justifyContent: 'space-between', alignItems: { xs: 'flex-start', sm: 'center' } }}
                  >
                    <Stack direction="row" spacing={0.75} sx={{ alignItems: 'center' }}>
                      <Typography
                        variant="subtitle2"
                        component="label"
                        htmlFor={`lab-param-${parameter.id}`}
                        sx={{ fontWeight: 700, color: DESIGN_TOKENS.colors.deepNavy }}
                      >
                        {parameter.name}
                        {parameter.required !== false ? (
                          <Box component="span" sx={{ color: DESIGN_TOKENS.colors.primaryBlue, ml: 0.4 }}>
                            *
                          </Box>
                        ) : (
                          ''
                        )}
                      </Typography>
                      {isValidInRange && (
                        <CheckCircleOutlineRoundedIcon sx={{ fontSize: 16, color: DESIGN_TOKENS.colors.emerald }} />
                      )}
                      {hasAdvisory && (
                        <WarningAmberRoundedIcon sx={{ fontSize: 16, color: DESIGN_TOKENS.colors.warning }} />
                      )}
                    </Stack>

                    {activeRange ? (
                      <Chip
                        size="small"
                        label={
                          activeRange.minValue === null
                            ? `Referencia: < ${activeRange.maxValue} ${parameter.unit}`
                            : `Referencia: ${activeRange.minValue} – ${activeRange.maxValue} ${parameter.unit}`
                        }
                        sx={{
                          bgcolor: DESIGN_TOKENS.colors.deepNavy,
                          color: '#E0F2FE',
                          fontSize: '0.73rem',
                          fontWeight: 700,
                        }}
                      />
                    ) : (
                      <Chip
                        size="small"
                        label="Sin rango verificado para este grupo"
                        sx={{
                          bgcolor: DESIGN_TOKENS.colors.warningSoft,
                          color: DESIGN_TOKENS.colors.warning,
                          border: '1px solid rgba(180, 83, 9, 0.30)',
                          fontSize: '0.73rem',
                          fontWeight: 700,
                        }}
                      />
                    )}
                  </Stack>

                  <Grid container spacing={2}>
                    <Grid size={{ xs: 12, sm: 7 }}>
                      <TextField
                        id={`lab-param-${parameter.id}`}
                        label="Valor obtenido"
                        placeholder="Ej. 13.5"
                        value={currentInput.rawValue}
                        onChange={(event) => onChangeValue(parameter.id, event.target.value)}
                        error={showError}
                        helperText={
                          showError
                            ? fieldCheck.error
                            : fieldCheck.advisory ||
                              (activeRange
                                ? `Fuente: ${activeRange.source}${activeRange.methodologyNote ? ` · ${activeRange.methodologyNote}` : ''}`
                                : 'No existe un intervalo verificado disponible para este parámetro en el grupo poblacional seleccionado.')
                        }
                        fullWidth
                        size="small"
                        disabled={isSubmitting}
                        slotProps={{
                          htmlInput: {
                            inputMode: 'decimal',
                            'aria-label': `Valor de ${parameter.name}`,
                          },
                          formHelperText: {
                            sx: {
                              overflowWrap: 'anywhere',
                              wordBreak: 'break-word',
                              color: showError
                                ? DESIGN_TOKENS.colors.error
                                : hasAdvisory
                                  ? DESIGN_TOKENS.colors.warning
                                  : DESIGN_TOKENS.colors.textSecondary,
                            },
                          },
                        }}
                      />
                    </Grid>

                    <Grid size={{ xs: 12, sm: 5 }}>
                      <FormControl fullWidth size="small" disabled={isSubmitting}>
                        <InputLabel id={`lab-unit-label-${parameter.id}`}>Unidad</InputLabel>
                        <Select
                          labelId={`lab-unit-label-${parameter.id}`}
                          id={`lab-unit-${parameter.id}`}
                          name={`labUnit-${parameter.id}`}
                          value={currentInput.unit}
                          label="Unidad"
                          onChange={(event) => onChangeUnit(parameter.id, event.target.value)}
                        >
                          {allowedUnits.map((unitOption) => (
                            <MenuItem key={unitOption} value={unitOption}>
                              {unitOption}
                            </MenuItem>
                          ))}
                        </Select>
                      </FormControl>
                    </Grid>
                  </Grid>
                </Stack>
              </Box>
            );
          })}
        </Stack>

        {!isServiceAvailable && (
          <Alert severity="warning" variant="outlined">
            El servicio de análisis de laboratorio no está operativo en este momento. Cuando se
            habilite podrá enviar los valores validados.
          </Alert>
        )}

        <Box
          sx={{
            pt: 1.5,
            borderTop: `1px solid ${DESIGN_TOKENS.colors.border}`,
          }}
        >
          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            spacing={1.5}
            sx={{ justifyContent: 'flex-end' }}
          >
            <Button
              type="button"
              variant="outlined"
              color="inherit"
              startIcon={<CleaningServicesOutlinedIcon />}
              onClick={onClearForm}
              disabled={isSubmitting}
              sx={{ borderColor: DESIGN_TOKENS.colors.borderStrong, color: DESIGN_TOKENS.colors.textSecondary }}
            >
              Limpiar formulario
            </Button>
            <Button
              type="button"
              variant="outlined"
              color="primary"
              startIcon={<RefreshRoundedIcon />}
              onClick={onNewAnalysis}
              disabled={isSubmitting}
            >
              Nuevo análisis
            </Button>
            <Button
              type="submit"
              variant="contained"
              color="secondary"
              size="large"
              startIcon={<ScienceOutlinedIcon />}
              disabled={!isFormValid || !isServiceAvailable || isSubmitting}
              sx={{ px: 3.25 }}
            >
              {isSubmitting ? 'Analizando resultados...' : 'Analizar resultados'}
            </Button>
          </Stack>
        </Box>
      </Stack>
    </Paper>
  );
}
