import { useEffect, useRef } from 'react';
import { Box, Chip, Container, Grid, Stack, Typography } from '@mui/material';
import MonitorHeartOutlinedIcon from '@mui/icons-material/MonitorHeartOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { MedicalDisclaimer } from '../../../shared/components/MedicalDisclaimer';
import { StatusBanner } from '../../../shared/components/StatusBanner';
import { useXrayWorkspace } from '../hooks/useXrayWorkspace';
import { XrayDropzone } from '../components/XrayDropzone';
import { XrayViewer } from '../components/XrayViewer';
import { XrayConfigPanel } from '../components/XrayConfigPanel';
import { XrayResultsPanel } from '../components/XrayResultsPanel';

export function XrayAnalysisPage() {
  const {
    health,
    healthLoading,
    isReachable,
    isModelOperational,
    isCatalogAvailable,
    isAnalysisServiceReady,
    isPopulationSupportedForAi,
    xrayTypes,
    selectedXrayType,
    catalogLoading,
    catalogUnavailableMessage,
    selectedTypeId,
    setSelectedTypeId,
    ageValueRaw,
    ageUnit,
    ageValidation,
    populationProfile,
    setAgeValueRaw,
    setAgeUnit,
    previewUrl,
    fileMetadata,
    validationError,
    status,
    analysisResult,
    analysisError,
    selectFile,
    loadDemoSample,
    loadingDemoSample,
    clearFile,
    resetWorkspace,
    analyze,
    refreshAll,
  } = useXrayWorkspace();

  const resultsRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (status === 'completed' && analysisResult && resultsRef.current) {
      resultsRef.current.scrollIntoView?.({ behavior: 'smooth', block: 'nearest' });
    }
  }, [analysisResult, status]);

  return (
    <Box
      sx={{
        background: DESIGN_TOKENS.gradients.canvasXrayWorkspace,
        minHeight: 'calc(100vh - 74px)',
        pb: { xs: 5.5, md: 7.5 },
      }}
    >
      {/* Institutional Radiology Workstation Header */}
      <Box
        sx={{
          position: 'relative',
          overflow: 'hidden',
          bgcolor: DESIGN_TOKENS.colors.deepNavy,
          color: '#FFFFFF',
          py: { xs: 4, md: 5 },
          mb: { xs: 3.5, md: 4.5 },
          backgroundImage: DESIGN_TOKENS.gradients.xrayHeader,
          borderBottom: '1px solid rgba(56, 189, 248, 0.30)',
          boxShadow: '0 14px 36px -20px rgba(9, 26, 46, 0.55)',
        }}
      >
        <Box
          aria-hidden="true"
          sx={{
            position: 'absolute',
            inset: 0,
            opacity: 0.14,
            backgroundImage:
              'linear-gradient(rgba(56, 189, 248, 0.30) 1px, transparent 1px), linear-gradient(90deg, rgba(56, 189, 248, 0.24) 1px, transparent 1px)',
            backgroundSize: '36px 36px',
            pointerEvents: 'none',
          }}
        />
        <Box
          aria-hidden="true"
          sx={{
            position: 'absolute',
            right: -60,
            top: -80,
            width: 280,
            height: 280,
            borderRadius: '50%',
            border: '1px solid rgba(56, 189, 248, 0.24)',
            background: 'radial-gradient(circle, rgba(56, 189, 248, 0.20) 0%, transparent 70%)',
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
                    bgcolor: 'rgba(56, 189, 248, 0.18)',
                    border: '1px solid rgba(56, 189, 248, 0.36)',
                  }}
                >
                  <MonitorHeartOutlinedIcon sx={{ color: DESIGN_TOKENS.colors.skyBlue, fontSize: 18 }} />
                </Box>
                <Typography
                  variant="overline"
                  sx={{ color: DESIGN_TOKENS.colors.skyBlue, fontWeight: 700, letterSpacing: '0.1em' }}
                >
                  Estación de imagenología
                </Typography>
              </Stack>
              <Typography
                variant="h3"
                component="h1"
                sx={{ fontSize: { xs: '1.8rem', md: '2.35rem' }, color: '#FFFFFF' }}
              >
                Análisis de radiografías (rayos X)
              </Typography>
              <Typography variant="body2" sx={{ color: 'rgba(241, 245, 249, 0.88)', maxWidth: 700 }}>
                Inspeccione radiografías JPG o PNG con zoom y desplazamiento en el visor clínico,
                identifique el grupo poblacional y ejecute inferencia DenseNet-121 en adultos y
                adultos mayores.
              </Typography>
            </Stack>

            <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 1 }}>
              <Chip
                label="JPG / PNG · Máx. 10 MB"
                size="small"
                sx={{
                  bgcolor: 'rgba(255, 255, 255, 0.11)',
                  color: '#F1F5F9',
                  border: '1px solid rgba(255, 255, 255, 0.24)',
                  backdropFilter: 'blur(6px)',
                }}
              />
              <Chip
                label="DenseNet-121 · Adultos ≥ 18"
                size="small"
                sx={{
                  bgcolor: 'rgba(56, 189, 248, 0.20)',
                  color: '#E0F2FE',
                  border: '1px solid rgba(56, 189, 248, 0.40)',
                  backdropFilter: 'blur(6px)',
                }}
              />
              <Chip
                label="Procesamiento temporal"
                size="small"
                sx={{
                  bgcolor: 'rgba(16, 185, 129, 0.20)',
                  color: DESIGN_TOKENS.colors.softMint,
                  border: '1px solid rgba(16, 185, 129, 0.40)',
                  backdropFilter: 'blur(6px)',
                }}
              />
            </Stack>
          </Stack>
        </Container>
      </Box>

      <Container maxWidth="xl" className="sanova-fade-in">
        <Stack spacing={3}>
          {healthLoading && !isReachable && (
            <StatusBanner
              severity="info"
              title="Conectando con el servidor de análisis..."
              description="Verificando la disponibilidad del backend y del modelo radiográfico. En servidores en la nube el primer arranque puede tardar unos segundos."
            />
          )}

          {!healthLoading && !isReachable && (
            <StatusBanner
              severity="error"
              title="Servidor no disponible"
              description="No se detecta conexión con el backend. El visor local y la validación de archivos siguen operativos."
              onRetry={refreshAll}
            />
          )}

          {!healthLoading && !catalogLoading && isReachable && !isAnalysisServiceReady && (
            <StatusBanner
              severity="warning"
              title="Servicio parcialmente disponible · Inferencia radiográfica pendiente"
              description={
                !isModelOperational
                  ? health?.models.xray.detail ||
                    'El modelo de análisis radiográfico aún no está disponible. El visor y la validación de imágenes se encuentran listos para uso inmediato.'
                  : catalogUnavailableMessage ||
                    'El catálogo de tipos de radiografía aún no se encuentra disponible.'
              }
              onRetry={refreshAll}
            />
          )}

          <Grid container spacing={3} sx={{ alignItems: 'flex-start' }}>
            <Grid size={{ xs: 12, lg: 7.5 }}>
              <Stack spacing={3}>
                {previewUrl && fileMetadata ? (
                  <XrayViewer
                    previewUrl={previewUrl}
                    metadata={fileMetadata}
                    onReplaceFile={selectFile}
                    onRemoveFile={clearFile}
                    disabled={status === 'processing'}
                  />
                ) : (
                  <XrayDropzone
                    onFileSelected={selectFile}
                    validationError={validationError}
                    disabled={status === 'processing'}
                  />
                )}

                {previewUrl && validationError && (
                  <StatusBanner
                    severity="error"
                    title="Error al validar el archivo seleccionado"
                    description={validationError}
                  />
                )}

                <Box ref={resultsRef}>
                  <XrayResultsPanel
                    status={status}
                    result={analysisResult}
                    error={analysisError}
                    isAnalysisServiceReady={isAnalysisServiceReady}
                    isCatalogAvailable={isCatalogAvailable}
                    isModelOperational={isModelOperational}
                    isPopulationSupportedForAi={isPopulationSupportedForAi}
                    populationLabel={populationProfile?.label ?? selectedXrayType?.name ?? null}
                  />
                </Box>
              </Stack>
            </Grid>

            <Grid size={{ xs: 12, lg: 4.5 }}>
              <Stack spacing={3}>
                <XrayConfigPanel
                  status={status}
                  xrayTypes={xrayTypes}
                  selectedXrayType={selectedXrayType}
                  catalogLoading={catalogLoading}
                  catalogUnavailableMessage={catalogUnavailableMessage}
                  selectedTypeId={selectedTypeId}
                  onSelectType={setSelectedTypeId}
                  ageValueRaw={ageValueRaw}
                  ageUnit={ageUnit}
                  ageValidation={ageValidation}
                  populationProfile={populationProfile}
                  onChangeAgeValue={setAgeValueRaw}
                  onChangeAgeUnit={setAgeUnit}
                  fileMetadata={fileMetadata}
                  isAnalysisServiceReady={isAnalysisServiceReady}
                  isModelOperational={isModelOperational}
                  isPopulationSupportedForAi={isPopulationSupportedForAi}
                  loadingDemoSample={loadingDemoSample}
                  onLoadDemoSample={(samplePath, filename) => {
                    void loadDemoSample(samplePath, filename);
                  }}
                  onAnalyze={() => {
                    void analyze();
                  }}
                  onClear={clearFile}
                  onNewAnalysis={resetWorkspace}
                />

                <MedicalDisclaimer compact />
              </Stack>
            </Grid>
          </Grid>
        </Stack>
      </Container>
    </Box>
  );
}
