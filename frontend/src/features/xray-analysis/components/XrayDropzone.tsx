import { useRef, useState } from 'react';
import type { ChangeEvent, DragEvent } from 'react';
import { Alert, Box, Button, Chip, Paper, Stack, Typography } from '@mui/material';
import CloudUploadOutlinedIcon from '@mui/icons-material/CloudUploadOutlined';
import ImageOutlinedIcon from '@mui/icons-material/ImageOutlined';
import { DESIGN_TOKENS } from '../../../app/tokens';

interface XrayDropzoneProps {
  onFileSelected: (file: File) => void;
  validationError: string | null;
  disabled?: boolean;
}

export function XrayDropzone({
  onFileSelected,
  validationError,
  disabled = false,
}: XrayDropzoneProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const openFilePicker = () => {
    if (!disabled) {
      inputRef.current?.click();
    }
  };

  const handleInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    const selected = event.target.files?.[0];
    if (selected) {
      onFileSelected(selected);
    }
    event.target.value = '';
  };

  const handleDragOver = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    if (!disabled) {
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
    if (disabled) return;
    const droppedFile = event.dataTransfer.files?.[0];
    if (droppedFile) {
      onFileSelected(droppedFile);
    }
  };

  return (
    <Stack spacing={2}>
      <Paper
        variant="outlined"
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        sx={{
          p: { xs: 4, sm: 5.5 },
          textAlign: 'center',
          position: 'relative',
          overflow: 'hidden',
          borderWidth: 2,
          borderStyle: 'dashed',
          borderColor: isDragging
            ? DESIGN_TOKENS.colors.skyBlue
            : validationError
              ? DESIGN_TOKENS.colors.error
              : 'rgba(56, 189, 248, 0.45)',
          background: isDragging
            ? 'radial-gradient(circle at 50% 40%, rgba(56, 189, 248, 0.28), transparent 65%), linear-gradient(145deg, #0F2742 0%, #163E6C 100%)'
            : 'radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.22), transparent 58%), linear-gradient(155deg, #0F2742 0%, #123357 60%, #0E3B56 100%)',
          color: '#FFFFFF',
          borderRadius: '22px',
          boxShadow: DESIGN_TOKENS.shadows.elevated,
          transition: 'all 220ms ease',
          cursor: disabled ? 'not-allowed' : 'pointer',
          '&:hover': !disabled
            ? {
                borderColor: DESIGN_TOKENS.colors.skyBlue,
                transform: 'translateY(-2px)',
                boxShadow: '0 24px 52px -18px rgba(9, 26, 46, 0.65)',
              }
            : undefined,
        }}
        onClick={openFilePicker}
      >
        <Box
          aria-hidden="true"
          sx={{
            position: 'absolute',
            inset: 0,
            opacity: 0.12,
            backgroundImage:
              'linear-gradient(rgba(56, 189, 248, 0.35) 1px, transparent 1px), linear-gradient(90deg, rgba(56, 189, 248, 0.35) 1px, transparent 1px)',
            backgroundSize: '30px 30px',
            pointerEvents: 'none',
          }}
        />

        <label htmlFor="xray-dropzone-file-input" style={{ display: 'none' }}>
          Seleccionar imagen radiográfica
        </label>
        <input
          id="xray-dropzone-file-input"
          name="xrayFile"
          ref={inputRef}
          type="file"
          aria-label="Seleccionar imagen radiográfica"
          accept=".jpg,.jpeg,.png,image/jpeg,image/png"
          onChange={handleInputChange}
          style={{ display: 'none' }}
          disabled={disabled}
        />

        <Stack spacing={2.25} sx={{ alignItems: 'center', maxWidth: 480, mx: 'auto', position: 'relative', zIndex: 1 }}>
          <Box
            sx={{
              width: 74,
              height: 74,
              borderRadius: '20px',
              display: 'grid',
              placeItems: 'center',
              background: isDragging
                ? 'linear-gradient(135deg, #10B981 0%, #38BDF8 100%)'
                : 'linear-gradient(135deg, #2563EB 0%, #38BDF8 100%)',
              color: '#FFFFFF',
              boxShadow: '0 14px 30px -10px rgba(56, 189, 248, 0.60)',
              border: '1px solid rgba(255, 255, 255, 0.28)',
              transition: 'all 220ms ease',
            }}
          >
            <CloudUploadOutlinedIcon sx={{ fontSize: 36 }} />
          </Box>

          <Stack spacing={0.85}>
            <Typography variant="h6" sx={{ color: '#FFFFFF', fontSize: '1.2rem' }}>
              Arrastre y suelte una radiografía aquí
            </Typography>
            <Typography variant="body2" sx={{ color: 'rgba(226, 232, 240, 0.86)' }}>
              O seleccione un archivo desde su equipo para validarlo y abrirlo en el visor
              interactivo. La imagen permanece solo de forma temporal en esta sesión.
            </Typography>
          </Stack>

          <Button
            variant="contained"
            color="primary"
            size="large"
            startIcon={<ImageOutlinedIcon />}
            onClick={(event) => {
              event.stopPropagation();
              openFilePicker();
            }}
            disabled={disabled}
            sx={{ px: 3.25 }}
          >
            Seleccionar radiografía
          </Button>

          <Stack direction="row" sx={{ flexWrap: 'wrap', justifyContent: 'center', gap: 1, pt: 0.5 }}>
            {['Solo radiografía de tórax (escala de grises)', 'Formatos: JPG / PNG', 'Tamaño máximo: 10 MB'].map((text) => (
              <Chip
                key={text}
                label={text}
                size="small"
                sx={{
                  bgcolor: 'rgba(255, 255, 255, 0.10)',
                  color: '#E0F2FE',
                  border: '1px solid rgba(56, 189, 248, 0.30)',
                  fontSize: '0.74rem',
                }}
              />
            ))}
          </Stack>
        </Stack>
      </Paper>

      {validationError && (
        <Alert severity="error" variant="outlined" role="alert">
          {validationError}
        </Alert>
      )}
    </Stack>
  );
}
