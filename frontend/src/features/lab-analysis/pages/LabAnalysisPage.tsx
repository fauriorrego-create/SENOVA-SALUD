import { useEffect, useRef } from 'react';
import {
  Box,
  Button,
  Chip,
  Container,
  Divider,
  Grid,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import BiotechOutlinedIcon from '@mui/icons-material/BiotechOutlined';
import CheckCircleOutlineRoundedIcon from '@mui/icons-material/CheckCircleOutlineRounded';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { LoadingState } from '../../../shared/components/LoadingState';
import { MedicalDisclaimer } from '../../../shared/components/MedicalDisclaimer';
import { StatusBanner } from '../../../shared/components/StatusBanner';
import { useLabWorkspace } from '../hooks/useLabWorkspace';
import { LabTestSelector } from '../components/LabTestSelector';
import { LabDocumentUploadCard } from '../components/LabDocumentUploadCard';
import { LabDynamicForm } from '../components/LabDynamicForm';
import { LabResultsPanel } from '../components/LabResultsPanel';
import { LabAcademicMlDemoPanel } from '../components/LabAcademicMlDemoPanel';

export function LabAnalysisPage() {
  const {
    health,
    healthLoading,
    isReachable,
    isLabServiceOperational,
    isLabMlDemoOperational,
    activeDemoPresetId,
    tests,
    catalogLoading,
    catalogError,
    selectedTestId,
    testDetail,
    testDetailLoading,
    selectedContext,
    setSelectedContext,
    ageYearsRaw,
    ageUnit,
    ageTouched,
    updateAgeYears,
    updateAgeUnit,
    inputs,
    touchedFields,
    submitAttempted,
    validation,
    status,
    analysisResult,
    analysisError,
    selectTest,
    updateParameterValue,
    updateParameterUnit,
    clearForm,
    resetWorkspace,
    submitAnalysis,
    runAcademicMlDemo,
    runDeterministicRulesDemo,
    extractingDocument,
    extractionProgress,
    extractionProgressPercent,
    extractionResult,
    extractionError,
    extractedFileName,
    uploadLabDocument,
    clearExtraction,
    refreshAll,
  } = useLabWorkspace();

  const resultsRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (status === 'completed' && analysisResult && resultsRef.current) {
      resultsRef.current.scrollIntoView?.({ behavior: 'smooth', block: 'nearest' });
    }
  }, [analysisResult, status]);

  const hasCatalog = tests.length > 0;

  return (
    <Box
      sx={{
        background: DESIGN_TOKENS.gradients.canvasLabWorkspace,
        minHeight: 'calc(100vh - 74px)',
        pb: { xs: 5.5, md: 7.5 },
      }}
    >
      {/* Institutional Clinical Laboratory Header */}
      <Box
        sx={{
          position: 'relative',
          overflow: 'hidden',
          bgcolor: DESIGN_TOKENS.colors.deepNavy,
          color: '#FFFFFF',
          py: { xs: 4, md: 5 },
          mb: { xs: 3.5, md: 4.5 },
          backgroundImage: DESIGN_TOKENS.gradients.labHeader,
          borderBottom: '1px solid rgba(16, 185, 129, 0.34)',
          boxShadow: '0 14px 36px -20px rgba(9, 26, 46, 0.55)',
        }}
      >
        <Box
          aria-hidden="true"
          sx={{
            position: 'absolute',
            inset: 0,
            opacity: 0.14,
            backgroundImage: 'radial-gradient(rgba(209, 250, 229, 0.45) 1px, transparent 1px)',
            backgroundSize: '26px 26px',
            pointerEvents: 'none',
          }}
        />
        <Box
          aria-hidden="true"
          sx={{
            position: 'absolute',
            right: -50,
            bottom: -90,
            width: 300,
            height: 300,
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(16, 185, 129, 0.24) 0%, transparent 70%)',
            pointerEvents: 'none',
          }}
        />

        <Container maxWidth="xl" sx={{ position: 'relative', zIndex: 1 }}>
          <Stack
            direction={{ xs: 'column', md: 'row' }}
            spacing={2.5}
            sx={{ alignItems: { xs: 'flex-start', md: 'center' }, justifyContent: 'space-between' }}
          >
            <Stack spacing={0.9}>
              <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                <Box
                  sx={{
                    width: 30,
                    height: 30,
                    borderRadius: '9px',
                    display: 'grid',
                    placeItems: 'center',
                    bgcolor: 'rgba(16, 185, 129, 0.20)',
                    border: '1px solid rgba(209, 250, 229, 0.38)',
                  }}
                >
                  <BiotechOutlinedIcon sx={{ color: DESIGN_TOKENS.colors.softMint, fontSize: 18 }} />
                </Box>
                <Typography
                  variant="overline"
                  sx={{ color: DESIGN_TOKENS.colors.softMint, fontWeight: 700, letterSpacing: '0.1em' }}
                >
                  Estación de análisis clínico
                </Typography>
              </Stack>
              <Typography
                variant="h3"
                component="h1"
                sx={{ fontSize: { xs: '1.8rem', md: '2.35rem' }, color: '#FFFFFF' }}
              >
                Análisis de resultados de laboratorio
              </Typography>
              <Typography variant="body2" sx={{ color: 'rgba(241, 245, 249, 0.88)', maxWidth: 700 }}>
                Seleccione un examen del catálogo verificado, indique la edad en días, meses o años
                para clasificar el grupo poblacional y compare sus valores frente a referencias
                clínicas diferenciadas.
              </Typography>
            </Stack>

            <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 1 }}>
              <Chip
                label="5 grupos poblacionales"
                size="small"
                sx={{
                  bgcolor: 'rgba(16, 185, 129, 0.22)',
                  color: DESIGN_TOKENS.colors.softMint,
                  border: '1px solid rgba(16, 185, 129, 0.44)',
                  backdropFilter: 'blur(6px)',
                }}
              />
              <Chip
                label="Referencias NIH / ADA / NHLBI"
                size="small"
                sx={{
                  bgcolor: 'rgba(56, 189, 248, 0.20)',
                  color: '#E0F2FE',
                  border: '1px solid rgba(56, 189, 248, 0.38)',
                  backdropFilter: 'blur(6px)',
                }}
              />
              <Chip
                label="Sin almacenamiento personal"
                size="small"
                sx={{
                  bgcolor: 'rgba(255, 255, 255, 0.11)',
                  color: '#F1F5F9',
                  border: '1px solid rgba(255, 255, 255, 0.24)',
                  backdropFilter: 'blur(6px)',
                }}
              />
            </Stack>
          </Stack>
        </Container>
      </Box>

      <Container maxWidth="xl" className="sanova-fade-in">
        <Stack spacing={3}>
          {!healthLoading && !isReachable && (
            <StatusBanner
              severity="error"
              title="Servidor no disponible"
              description="No fue posible conectar con el servicio de laboratorio. Verifique que el backend esté en ejecución."
              onRetry={refreshAll}
            />
          )}

          {!hasCatalog && (healthLoading || catalogLoading) ? (
            <LoadingState
              variant="skeleton"
              title="Consultando catálogo de pruebas de laboratorio"
            />
          ) : hasCatalog ? (
            <Grid container spacing={3} sx={{ alignItems: 'flex-start' }}>
              <Grid size={{ xs: 12, lg: 7 }}>
                <Stack spacing={3}>
                  <LabDocumentUploadCard
                    disabled={!isReachable || status === 'processing'}
                    isExtracting={extractingDocument}
                    progressLabel={extractionProgress}
                    progressPercent={extractionProgressPercent}
                    extractedFileName={extractedFileName}
                    extractionResult={extractionResult}
                    extractionError={extractionError}
                    onUploadFile={(file) => {
                      void uploadLabDocument(file);
                    }}
                    onClearExtraction={clearExtraction}
                  />

                  <LabTestSelector
                    tests={tests}
                    selectedTestId={selectedTestId}
                    loading={catalogLoading}
                    errorMessage={catalogError}
                    onSelectTest={(id) => {
                      void selectTest(id);
                    }}
                    onRefresh={refreshAll}
                  />

                  {testDetailLoading && (
                    <LoadingState
                      variant="skeleton"
                      title="Cargando parámetros e intervalos de referencia"
                    />
                  )}

                  {testDetail && !testDetailLoading && (
                    <LabDynamicForm
                      testDetail={testDetail}
                      selectedContext={selectedContext}
                      onSelectContext={setSelectedContext}
                      ageYearsRaw={ageYearsRaw}
                      ageUnit={ageUnit}
                      ageTouched={ageTouched}
                      ageValidation={validation.ageValidation}
                      onChangeAgeYears={updateAgeYears}
                      onChangeAgeUnit={updateAgeUnit}
                      inputs={inputs}
                      touchedFields={touchedFields}
                      submitAttempted={submitAttempted}
                      contextError={validation.contextError}
                      fieldValidations={validation.fieldValidations}
                      isFormValid={validation.isValid}
                      isServiceAvailable={isLabServiceOperational}
                      isSubmitting={status === 'processing'}
                      onChangeValue={updateParameterValue}
                      onChangeUnit={updateParameterUnit}
                      onSubmit={() => {
                        void submitAnalysis();
                      }}
                      onClearForm={clearForm}
                      onNewAnalysis={resetWorkspace}
                    />
                  )}

                  <LabAcademicMlDemoPanel
                    isMlDemoAvailable={isLabMlDemoOperational}
                    isRulesAvailable={isLabServiceOperational}
                    isBusy={status === 'processing' || testDetailLoading}
                    activePresetId={activeDemoPresetId}
                    onRunPreset={(preset) => {
                      void runAcademicMlDemo(preset);
                    }}
                    onRunRulesPreset={(preset) => {
                      void runDeterministicRulesDemo(preset);
                    }}
                  />
                </Stack>
              </Grid>

              <Grid size={{ xs: 12, lg: 5 }}>
                <Stack spacing={3} ref={resultsRef}>
                  <LabResultsPanel
                    status={status}
                    result={analysisResult}
                    error={analysisError}
                  />
                  {status !== 'completed' && <MedicalDisclaimer compact />}
                </Stack>
              </Grid>
            </Grid>
          ) : (
            <Grid container spacing={3} sx={{ alignItems: 'stretch' }}>
              <Grid size={{ xs: 12, lg: 7 }}>
                <Paper
                  variant="outlined"
                  sx={{
                    p: { xs: 3, sm: 3.5 },
                    height: '100%',
                    background: DESIGN_TOKENS.gradients.cardTealSurface,
                    borderColor: 'rgba(13, 148, 136, 0.24)',
                    boxShadow: DESIGN_TOKENS.shadows.card,
                  }}
                >
                  <Stack spacing={2.5}>
                    <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 1 }}>
                      <Typography variant="h6" component="h2" sx={{ color: DESIGN_TOKENS.colors.deepNavy }}>
                        Catálogo de pruebas de laboratorio pendiente de habilitación
                      </Typography>
                      <Chip
                        size="small"
                        label={
                          health?.database.status === 'operational'
                            ? 'Base de datos conectada'
                            : 'Base de datos pendiente'
                        }
                        sx={{
                          bgcolor:
                            health?.database.status === 'operational'
                              ? DESIGN_TOKENS.colors.softMint
                              : DESIGN_TOKENS.colors.warningSoft,
                          color:
                            health?.database.status === 'operational'
                              ? DESIGN_TOKENS.colors.emeraldDark
                              : DESIGN_TOKENS.colors.warning,
                        }}
                      />
                    </Stack>

                    <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                      {catalogError ||
                        'Los formularios dinámicos de laboratorio se construyen directamente a partir de los catálogos e intervalos verificados en PostgreSQL. Sanova no muestra parámetros ni rangos inventados.'}
                    </Typography>

                    <Divider />

                    <Grid container spacing={2}>
                      {[
                        {
                          step: '1',
                          title: 'Catálogo de pruebas',
                          detail: 'Consulta dinámica desde la base de datos verificada.',
                        },
                        {
                          step: '2',
                          title: 'Edad y grupo poblacional',
                          detail: 'Clasificación automática en 5 grupos etarios y validación de unidades.',
                        },
                        {
                          step: '3',
                          title: 'Comparación visual',
                          detail: 'Barras interactivas, fuentes verificadas y transparencia clínica.',
                        },
                      ].map((stage) => (
                        <Grid key={stage.step} size={{ xs: 12, sm: 4 }}>
                          <Box
                            sx={{
                              p: 2,
                              height: '100%',
                              borderRadius: '14px',
                              bgcolor: '#FFFFFF',
                              border: '1px solid rgba(13, 148, 136, 0.20)',
                            }}
                          >
                            <Typography
                              variant="caption"
                              sx={{ color: DESIGN_TOKENS.colors.medicalTeal, fontWeight: 700 }}
                            >
                              PASO {stage.step}
                            </Typography>
                            <Typography
                              variant="subtitle2"
                              sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700, mt: 0.25 }}
                            >
                              {stage.title}
                            </Typography>
                            <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                              {stage.detail}
                            </Typography>
                          </Box>
                        </Grid>
                      ))}
                    </Grid>

                    <Box sx={{ pt: 0.5 }}>
                      <Button
                        variant="contained"
                        color="secondary"
                        startIcon={<RefreshRoundedIcon />}
                        onClick={refreshAll}
                        disabled={catalogLoading}
                      >
                        {catalogLoading ? 'Consultando catálogo...' : 'Verificar disponibilidad del catálogo'}
                      </Button>
                    </Box>
                  </Stack>
                </Paper>
              </Grid>

              <Grid size={{ xs: 12, lg: 5 }}>
                <Stack spacing={3} sx={{ height: '100%' }}>
                  <Paper
                    variant="outlined"
                    sx={{
                      p: 3,
                      background: DESIGN_TOKENS.gradients.cardBlueSurface,
                      borderColor: 'rgba(37, 99, 235, 0.22)',
                      flexGrow: 1,
                    }}
                  >
                    <Stack spacing={1.5}>
                      <Typography
                        variant="subtitle1"
                        sx={{ fontWeight: 700, color: DESIGN_TOKENS.colors.deepNavy }}
                      >
                        Criterios clínicos aplicados
                      </Typography>
                      {[
                        'Solo se presentan pruebas, parámetros e intervalos provenientes de fuentes clínicas verificadas.',
                        'Los valores fuera del intervalo de referencia no se rechazan si son compatibles con la prueba.',
                        'Si no existe un rango verificado para una población, se informa sin inventar valores.',
                        'Los resultados y edades ingresadas se procesan temporalmente y nunca se almacenan.',
                      ].map((rule) => (
                        <Stack key={rule} direction="row" spacing={1.25} sx={{ alignItems: 'flex-start' }}>
                          <CheckCircleOutlineRoundedIcon
                            sx={{
                              fontSize: 18,
                              color: DESIGN_TOKENS.colors.emeraldDark,
                              mt: 0.2,
                              flexShrink: 0,
                            }}
                          />
                          <Typography variant="body2" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                            {rule}
                          </Typography>
                        </Stack>
                      ))}
                    </Stack>
                  </Paper>

                  <MedicalDisclaimer compact />
                </Stack>
              </Grid>
            </Grid>
          )}
        </Stack>
      </Container>
    </Box>
  );
}
