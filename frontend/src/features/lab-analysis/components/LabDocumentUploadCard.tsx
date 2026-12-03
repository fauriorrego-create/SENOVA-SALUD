import { useRef, useState } from 'react';
import type { ChangeEvent, DragEvent } from 'react';
import {
  Alert,
  AlertTitle,
  Box,
  Button,
  Chip,
  LinearProgress,
  Paper,
  Stack,
  Tooltip,
  Typography,
} from '@mui/material';
import UploadFileOutlinedIcon from '@mui/icons-material/UploadFileOutlined';
import AutoFixHighRoundedIcon from '@mui/icons-material/AutoFixHighRounded';
import CheckCircleOutlineRoundedIcon from '@mui/icons-material/CheckCircleOutlineRounded';
import DescriptionOutlinedIcon from '@mui/icons-material/DescriptionOutlined';
import CloseRoundedIcon from '@mui/icons-material/CloseRounded';
import { DESIGN_TOKENS } from '../../../app/tokens';
import type { LabDocumentExtractionResponse } from '../types/lab.types';

interface LabDocumentUploadCardProps {
  disabled?: boolean;
  isExtracting: boolean;
  progressLabel: string | null;
  progressPercent: number | null;
  extractedFileName: string | null;
  extractionResult: LabDocumentExtractionResponse | null;
  extractionError: string | null;
  onUploadFile: (file: File) => void;
  onClearExtraction: () => void;
}

const SAMPLE_CBC_REPORT = [
  'REPORTE SINTETICO DE DEMOSTRACION - LABORATORIO CLINICO',
  'Edad: 34 años   Sexo: Femenino',
  'CUADRO HEMATICO / HEMOGRAMA',
  'Hemoglobina: 13.8 g/dL   (Ref: 12.0 - 16.0)',
  'Globulos rojos: 4.75 x10^6/uL',
  'Leucocitos: 7.400 /mm3',
  'Plaquetas: 265.000 /mm3',
  'Hematocrito: 41.2 %',
].join('\n');

const SAMPLE_METABOLIC_REPORT = [
  'REPORTE SINTETICO DE DEMOSTRACION - QUIMICA SANGUINEA',
  'Edad: 52 años   Sexo: Masculino   Condicion: Ayuno 10 horas',
  'Glucosa en ayunas: 106 mg/dL',
  'Colesterol total: 218 mg/dL',
  'Colesterol HDL: 48 mg/dL',
  'Trigliceridos: 174 mg/dL',
  'Creatinina serica: 0.98 mg/dL',
].join('\n');

export function LabDocumentUploadCard({
  disabled = false,
  isExtracting,
  progressLabel,
  progressPercent,
  extractedFileName,
  extractionResult,
  extractionError,
  onUploadFile,
  onClearExtraction,
}: LabDocumentUploadCardProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const openPicker = () => {
    if (!disabled && !isExtracting) {
      inputRef.current?.click();
    }
  };

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const selected = event.target.files?.[0];
    if (selected) {
      onUploadFile(selected);
    }
    event.target.value = '';
  };

  const handleDragOver = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    if (!disabled && !isExtracting) {
      setIsDragging(true);
    }
  };

  const handleDragLeave = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
    if (disabled || isExtracting) return;
    const dropped = event.dataTransfer.files?.[0];
    if (dropped) {
      onUploadFile(dropped);
    }
  };

  const triggerSampleUpload = (content: string, filename: string) => {
    if (disabled || isExtracting) return;
    const sampleFile = new File([content], filename, { type: 'text/plain' });
    onUploadFile(sampleFile);
  };

  return (
    <Paper
      variant="outlined"
      sx={{
        overflow: 'hidden',
        background: DESIGN_TOKENS.gradients.cardBlueSurface,
        borderColor: 'rgba(13, 148, 136, 0.30)',
        boxShadow: DESIGN_TOKENS.shadows.card,
      }}
    >
      {/* Header ribbon */}
      <Box
        sx={{
          px: 3,
          py: 1.85,
          background: 'linear-gradient(135deg, #0F2742 0%, #114357 58%, #0D9488 100%)',
          color: '#FFFFFF',
          borderBottom: '3px solid #38BDF8',
        }}
      >
        <Stack
          direction="row"
          sx={{ alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 1 }}
        >
          <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
            <Box
              sx={{
                width: 34,
                height: 34,
                borderRadius: '10px',
                display: 'grid',
                placeItems: 'center',
                bgcolor: 'rgba(56, 189, 248, 0.20)',
                border: '1px solid rgba(56, 189, 248, 0.42)',
                color: DESIGN_TOKENS.colors.skyBlue,
              }}
            >
              <AutoFixHighRoundedIcon fontSize="small" />
            </Box>
            <Box>
              <Typography variant="h6" component="h2" sx={{ color: '#FFFFFF', fontSize: '1.05rem', lineHeight: 1.2 }}>
                Subir examen para autocompletar
              </Typography>
              <Typography variant="caption" sx={{ color: 'rgba(226, 232, 240, 0.88)' }}>
                Cargue su resultado en PDF, foto/captura (JPG/PNG) o archivo TXT/CSV para llenar el formulario automáticamente.
              </Typography>
            </Box>
          </Stack>
          <Chip
            label="PDF · JPG / PNG · TXT"
            size="small"
            sx={{
              bgcolor: 'rgba(209, 250, 229, 0.18)',
              color: DESIGN_TOKENS.colors.softMint,
              border: '1px solid rgba(209, 250, 229, 0.38)',
              fontWeight: 700,
            }}
          />
        </Stack>
      </Box>

      <Stack spacing={2} sx={{ p: { xs: 2.25, sm: 2.75 } }}>
        {/* Dropzone */}
        <Box
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={openPicker}
          sx={{
            p: { xs: 2.25, sm: 2.75 },
            borderRadius: '16px',
            border: '2px dashed',
            borderColor: isDragging
              ? DESIGN_TOKENS.colors.medicalTeal
              : 'rgba(13, 148, 136, 0.36)',
            background: isDragging
              ? 'linear-gradient(145deg, #DCFCE7 0%, #E0F2FE 100%)'
              : 'linear-gradient(145deg, #F0FDFA 0%, #EFF6FF 100%)',
            cursor: disabled || isExtracting ? 'not-allowed' : 'pointer',
            transition: 'all 180ms ease',
            '&:hover': !disabled && !isExtracting
              ? {
                  borderColor: DESIGN_TOKENS.colors.primaryBlue,
                  boxShadow: '0 10px 24px -16px rgba(15, 39, 66, 0.35)',
                }
              : undefined,
          }}
        >
          <label htmlFor="lab-document-file-input" style={{ display: 'none' }}>
            Subir archivo de resultados de laboratorio
          </label>
          <input
            id="lab-document-file-input"
            name="labDocumentFile"
            ref={inputRef}
            type="file"
            aria-label="Subir archivo de resultados de laboratorio"
            accept=".pdf,.jpg,.jpeg,.png,.webp,.txt,.csv,application/pdf,image/jpeg,image/png,image/webp,text/plain,text/csv"
            onChange={handleFileChange}
            style={{ display: 'none' }}
            disabled={disabled || isExtracting}
          />

          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            spacing={2}
            sx={{ alignItems: { xs: 'flex-start', sm: 'center' }, justifyContent: 'space-between' }}
          >
            <Stack direction="row" spacing={1.75} sx={{ alignItems: 'center' }}>
              <Box
                sx={{
                  width: 48,
                  height: 48,
                  borderRadius: '14px',
                  display: 'grid',
                  placeItems: 'center',
                  background: 'linear-gradient(135deg, #0D9488 0%, #2563EB 100%)',
                  color: '#FFFFFF',
                  flexShrink: 0,
                  boxShadow: '0 10px 22px -10px rgba(37, 99, 235, 0.55)',
                }}
              >
                <UploadFileOutlinedIcon />
              </Box>
              <Box>
                <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                  Arrastre su resultado de laboratorio aquí o seleccione un archivo
                </Typography>
                <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                  Detecta automáticamente el examen, edad, contexto y valores (convirtiendo unidades como /mm³ o mmol/L). Procesamiento temporal sin almacenamiento.
                </Typography>
              </Box>
            </Stack>

            <Button
              type="button"
              variant="contained"
              color="secondary"
              startIcon={<UploadFileOutlinedIcon />}
              disabled={disabled || isExtracting}
              onClick={(event) => {
                event.stopPropagation();
                openPicker();
              }}
              sx={{ whiteSpace: 'nowrap', flexShrink: 0 }}
            >
              {isExtracting ? 'Leyendo...' : 'Subir examen'}
            </Button>
          </Stack>
        </Box>

        {/* Quick synthetic test-report triggers for fast demonstration */}
        <Stack
          direction="row"
          spacing={1}
          sx={{ alignItems: 'center', flexWrap: 'wrap', rowGap: 1 }}
        >
          <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary, fontWeight: 600 }}>
            Probar autocompletado con reporte de ejemplo:
          </Typography>
          <Button
            type="button"
            size="small"
            variant="outlined"
            color="secondary"
            startIcon={<DescriptionOutlinedIcon fontSize="small" />}
            disabled={disabled || isExtracting}
            onClick={() => triggerSampleUpload(SAMPLE_CBC_REPORT, 'ejemplo_hemograma.txt')}
            sx={{ bgcolor: '#FFFFFF', py: 0.35 }}
          >
            Ejemplo Hemograma
          </Button>
          <Button
            type="button"
            size="small"
            variant="outlined"
            color="primary"
            startIcon={<DescriptionOutlinedIcon fontSize="small" />}
            disabled={disabled || isExtracting}
            onClick={() => triggerSampleUpload(SAMPLE_METABOLIC_REPORT, 'ejemplo_perfil_metabolico.txt')}
            sx={{ bgcolor: '#FFFFFF', py: 0.35 }}
          >
            Ejemplo Perfil Metabólico
          </Button>
        </Stack>

        {/* Live extraction / OCR progress */}
        {isExtracting && (
          <Box
            sx={{
              p: 1.75,
              borderRadius: '12px',
              bgcolor: '#EFF6FF',
              border: '1px solid rgba(37, 99, 235, 0.24)',
            }}
          >
            <Stack spacing={1}>
              <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                {progressLabel || 'Extrayendo parámetros clínicos del documento...'}
              </Typography>
              <LinearProgress
                variant={progressPercent !== null ? 'determinate' : 'indeterminate'}
                value={progressPercent ?? undefined}
                color="secondary"
                sx={{ height: 7, borderRadius: 4 }}
              />
            </Stack>
          </Box>
        )}

        {/* Extraction error */}
        {extractionError && !isExtracting && (
          <Alert severity="error" variant="outlined" role="alert">
            <AlertTitle sx={{ fontWeight: 700 }}>No fue posible leer el examen cargado</AlertTitle>
            {extractionError}
          </Alert>
        )}

        {/* Successful auto-fill summary */}
        {extractionResult && !isExtracting && (
          <Box
            className="sanova-fade-in"
            sx={{
              p: 2,
              borderRadius: '14px',
              background: 'linear-gradient(145deg, #ECFDF5 0%, #F0F9FF 100%)',
              border: '1px solid rgba(16, 185, 129, 0.40)',
            }}
          >
            <Stack spacing={1.5}>
              <Stack
                direction="row"
                sx={{ justifyContent: 'space-between', alignItems: 'flex-start', gap: 1 }}
              >
                <Stack direction="row" spacing={1} sx={{ alignItems: 'center', flexWrap: 'wrap' }}>
                  <CheckCircleOutlineRoundedIcon sx={{ color: DESIGN_TOKENS.colors.emeraldDark, fontSize: 20 }} />
                  <Typography variant="subtitle2" sx={{ color: DESIGN_TOKENS.colors.deepNavy, fontWeight: 700 }}>
                    Formulario autocompletado ({extractionResult.extractedParameters.length}{' '}
                    {extractionResult.extractedParameters.length === 1 ? 'parámetro' : 'parámetros'})
                  </Typography>
                  {extractedFileName && (
                    <Chip
                      size="small"
                      label={extractedFileName}
                      sx={{
                        bgcolor: '#FFFFFF',
                        border: `1px solid ${DESIGN_TOKENS.colors.border}`,
                        fontSize: '0.72rem',
                      }}
                    />
                  )}
                </Stack>
                <Button
                  type="button"
                  size="small"
                  color="inherit"
                  onClick={onClearExtraction}
                  startIcon={<CloseRoundedIcon fontSize="small" />}
                  sx={{ minWidth: 'auto', color: DESIGN_TOKENS.colors.textSecondary }}
                >
                  Ocultar
                </Button>
              </Stack>

              <Stack direction="row" sx={{ flexWrap: 'wrap', gap: 0.75 }}>
                {extractionResult.extractedParameters.map((item) => {
                  const chip = (
                    <Chip
                      key={item.parameterId}
                      size="small"
                      label={`${item.parameterName}: ${item.value} ${item.unit}${item.convertedUnit ? ' ↻' : ''}`}
                      sx={{
                        bgcolor: item.convertedUnit ? '#DBEAFE' : DESIGN_TOKENS.colors.softMint,
                        color: item.convertedUnit
                          ? DESIGN_TOKENS.colors.primaryBlue
                          : DESIGN_TOKENS.colors.emeraldDark,
                        fontWeight: 700,
                        fontSize: '0.74rem',
                      }}
                    />
                  );
                  return item.conversionNote ? (
                    <Tooltip key={item.parameterId} title={item.conversionNote}>
                      {chip}
                    </Tooltip>
                  ) : (
                    chip
                  );
                })}
              </Stack>

              {extractionResult.warnings.length > 0 && (
                <Alert severity="warning" variant="outlined" sx={{ py: 0.5 }}>
                  <Stack spacing={0.35}>
                    {extractionResult.warnings.map((warn) => (
                      <Typography key={warn} variant="caption">
                        • {warn}
                      </Typography>
                    ))}
                  </Stack>
                </Alert>
              )}

              <Typography variant="caption" sx={{ color: DESIGN_TOKENS.colors.textSecondary }}>
                Verifique los valores completados en el formulario inferior y pulse{' '}
                <strong>«Analizar resultados»</strong> cuando esté listo.
              </Typography>
            </Stack>
          </Box>
        )}
      </Stack>
    </Paper>
  );
}
