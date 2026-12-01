import { useEffect, useRef, useState } from 'react';
import type { ChangeEvent, PointerEvent } from 'react';
import {
  Box,
  type BoxProps,
  Chip,
  Dialog,
  DialogContent,
  DialogTitle,
  IconButton,
  Paper,
  Stack,
  Tooltip,
  Typography,
} from '@mui/material';
import ZoomInRoundedIcon from '@mui/icons-material/ZoomInRounded';
import ZoomOutRoundedIcon from '@mui/icons-material/ZoomOutRounded';
import RestartAltRoundedIcon from '@mui/icons-material/RestartAltRounded';
import FitScreenRoundedIcon from '@mui/icons-material/FitScreenRounded';
import OpenInFullRoundedIcon from '@mui/icons-material/OpenInFullRounded';
import CloseRoundedIcon from '@mui/icons-material/CloseRounded';
import SwapHorizRoundedIcon from '@mui/icons-material/SwapHorizRounded';
import DeleteOutlineRoundedIcon from '@mui/icons-material/DeleteOutlineRounded';
import { DESIGN_TOKENS } from '../../../app/tokens';
import { formatDimensions, formatFileSize } from '../../../shared/utils/formatters';
import type { XrayFileMetadata } from '../types/xray.types';

interface XrayViewerProps {
  previewUrl: string;
  metadata: XrayFileMetadata;
  onReplaceFile: (file: File) => void;
  onRemoveFile: () => void;
  disabled?: boolean;
}

const MIN_ZOOM = 0.5;
const MAX_ZOOM = 4;
const ZOOM_STEP = 0.25;

const TOOLBAR_ICON_SX = {
  color: '#E2E8F0',
  bgcolor: 'rgba(255, 255, 255, 0.06)',
  border: '1px solid rgba(148, 163, 184, 0.20)',
  borderRadius: '9px',
  p: 0.7,
  transition: 'all 170ms ease',
  '&:hover': {
    bgcolor: 'rgba(56, 189, 248, 0.20)',
    borderColor: 'rgba(56, 189, 248, 0.48)',
    color: '#FFFFFF',
  },
  '&.Mui-disabled': {
    color: 'rgba(226, 232, 240, 0.32)',
    bgcolor: 'rgba(255, 255, 255, 0.03)',
    borderColor: 'rgba(148, 163, 184, 0.10)',
  },
} as const;

interface WheelCaptureBoxProps extends BoxProps {
  onNativeWheel: (event: WheelEvent) => void;
}

/**
 * Registra la rueda con { passive: false } para que preventDefault() funcione
 * y el zoom no desplace la página. React registra onWheel como pasivo.
 */
function WheelCaptureBox({ onNativeWheel, ...boxProps }: WheelCaptureBoxProps) {
  const elementRef = useRef<HTMLDivElement | null>(null);
  const handlerRef = useRef(onNativeWheel);

  useEffect(() => {
    handlerRef.current = onNativeWheel;
  });

  useEffect(() => {
    const element = elementRef.current;
    if (!element) return;
    const listener = (event: WheelEvent) => handlerRef.current(event);
    element.addEventListener('wheel', listener, { passive: false });
    return () => element.removeEventListener('wheel', listener);
  }, []);

  return <Box ref={elementRef} {...boxProps} />;
}

export function XrayViewer({
  previewUrl,
  metadata,
  onReplaceFile,
  onRemoveFile,
  disabled = false,
}: XrayViewerProps) {
  const replaceInputRef = useRef<HTMLInputElement | null>(null);
  const [zoom, setZoom] = useState<number>(1);
  const [fitMode, setFitMode] = useState<'contain' | 'actual'>('contain');
  const [offset, setOffset] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const [isPanning, setIsPanning] = useState<boolean>(false);
  const [expandedOpen, setExpandedOpen] = useState<boolean>(false);
  const panOriginRef = useRef<{ x: number; y: number }>({ x: 0, y: 0 });

  const zoomPercent = Math.round(zoom * 100);

  const handleZoomIn = () => {
    setFitMode('actual');
    setZoom((current) => Math.min(MAX_ZOOM, Number((current + ZOOM_STEP).toFixed(2))));
  };

  const handleZoomOut = () => {
    setZoom((current) => {
      const next = Math.max(MIN_ZOOM, Number((current - ZOOM_STEP).toFixed(2)));
      if (next <= 1) {
        setOffset({ x: 0, y: 0 });
      }
      return next;
    });
  };

  const handleResetZoom = () => {
    setZoom(1);
    setOffset({ x: 0, y: 0 });
    setFitMode('contain');
  };

  const handleFitContainer = () => {
    setZoom(1);
    setOffset({ x: 0, y: 0 });
    setFitMode('contain');
  };

  const handlePointerDown = (event: PointerEvent<HTMLDivElement>) => {
    if (zoom <= 1) return;
    setIsPanning(true);
    panOriginRef.current = {
      x: event.clientX - offset.x,
      y: event.clientY - offset.y,
    };
    event.currentTarget.setPointerCapture?.(event.pointerId);
  };

  const handlePointerMove = (event: PointerEvent<HTMLDivElement>) => {
    if (!isPanning || zoom <= 1) return;
    setOffset({
      x: event.clientX - panOriginRef.current.x,
      y: event.clientY - panOriginRef.current.y,
    });
  };

  const handlePointerUp = () => {
    setIsPanning(false);
  };

  const handleWheel = (event: WheelEvent) => {
    if (!event.ctrlKey && Math.abs(event.deltaY) < 4) return;
    event.preventDefault();
    if (event.deltaY < 0) {
      handleZoomIn();
    } else {
      handleZoomOut();
    }
  };

  const handleReplaceInput = (event: ChangeEvent<HTMLInputElement>) => {
    const nextFile = event.target.files?.[0];
    if (nextFile) {
      handleResetZoom();
      onReplaceFile(nextFile);
    }
    event.target.value = '';
  };

  const renderCanvas = (heightValue: number | string | Record<string, number | string>) => (
    <WheelCaptureBox
      onNativeWheel={handleWheel}
      onPointerDown={handlePointerDown}
      onPointerMove={handlePointerMove}
      onPointerUp={handlePointerUp}
      onPointerLeave={handlePointerUp}
      data-testid="xray-viewer-canvas"
      sx={{
        position: 'relative',
        height: heightValue,
        width: '100%',
        bgcolor: DESIGN_TOKENS.colors.radiologyCanvas,
        backgroundImage:
          'radial-gradient(circle at 50% 50%, rgba(37, 99, 235, 0.08), transparent 72%)',
        overflow: 'hidden',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        userSelect: 'none',
        cursor: zoom > 1 ? (isPanning ? 'grabbing' : 'grab') : 'default',
        touchAction: 'none',
      }}
    >
      <Box
        component="img"
        src={previewUrl}
        alt={`Vista previa de radiografía ${metadata.name}`}
        draggable={false}
        sx={{
          maxWidth: fitMode === 'contain' ? '100%' : 'none',
          maxHeight: fitMode === 'contain' ? '100%' : 'none',
          objectFit: 'contain',
          transform: `translate(${offset.x}px, ${offset.y}px) scale(${zoom})`,
          transition: isPanning ? 'none' : 'transform 140ms ease-out',
          transformOrigin: 'center center',
        }}
      />

      {zoom > 1 && (
        <Chip
          label="Arrastre la imagen para desplazar"
          size="small"
          sx={{
            position: 'absolute',
            bottom: 14,
            left: '50%',
            transform: 'translateX(-50%)',
            bgcolor: 'rgba(15, 39, 66, 0.88)',
            color: '#E0F2FE',
            border: '1px solid rgba(56, 189, 248, 0.40)',
            backdropFilter: 'blur(8px)',
            pointerEvents: 'none',
          }}
        />
      )}
    </WheelCaptureBox>
  );

  const renderToolbar = (inModal = false) => (
    <Stack
      direction="row"
      sx={{
        px: 2,
        py: 1.35,
        background: 'linear-gradient(90deg, #091A2E 0%, #0F2742 55%, #0D2D4C 100%)',
        borderBottom: '1px solid rgba(56, 189, 248, 0.22)',
        color: '#E2E8F0',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: 1,
      }}
    >
      <Stack direction="row" spacing={0.75} sx={{ alignItems: 'center', flexWrap: 'wrap' }}>
        <Tooltip title="Reducir zoom">
          <span>
            <IconButton
              aria-label="Reducir zoom"
              size="small"
              onClick={handleZoomOut}
              disabled={zoom <= MIN_ZOOM}
              sx={TOOLBAR_ICON_SX}
            >
              <ZoomOutRoundedIcon fontSize="small" />
            </IconButton>
          </span>
        </Tooltip>

        <Chip
          label={`${zoomPercent}%`}
          size="small"
          data-testid={inModal ? 'modal-zoom-level' : 'viewer-zoom-level'}
          sx={{
            bgcolor: 'rgba(56, 189, 248, 0.18)',
            color: DESIGN_TOKENS.colors.skyBlue,
            border: '1px solid rgba(56, 189, 248, 0.36)',
            minWidth: 62,
            fontWeight: 800,
          }}
        />

        <Tooltip title="Ampliar zoom">
          <span>
            <IconButton
              aria-label="Ampliar zoom"
              size="small"
              onClick={handleZoomIn}
              disabled={zoom >= MAX_ZOOM}
              sx={TOOLBAR_ICON_SX}
            >
              <ZoomInRoundedIcon fontSize="small" />
            </IconButton>
          </span>
        </Tooltip>

        <Tooltip title="Ajustar al contenedor">
          <IconButton
            aria-label="Ajustar imagen al contenedor"
            size="small"
            onClick={handleFitContainer}
            sx={TOOLBAR_ICON_SX}
          >
            <FitScreenRoundedIcon fontSize="small" />
          </IconButton>
        </Tooltip>

        <Tooltip title="Restablecer zoom y posición">
          <IconButton
            aria-label="Restablecer zoom"
            size="small"
            onClick={handleResetZoom}
            sx={TOOLBAR_ICON_SX}
          >
            <RestartAltRoundedIcon fontSize="small" />
          </IconButton>
        </Tooltip>
      </Stack>

      <Stack direction="row" spacing={0.75} sx={{ alignItems: 'center' }}>
        {!inModal && (
          <>
            <Tooltip title="Visualizar en pantalla ampliada">
              <IconButton
                aria-label="Abrir vista ampliada"
                size="small"
                onClick={() => setExpandedOpen(true)}
                sx={TOOLBAR_ICON_SX}
              >
                <OpenInFullRoundedIcon fontSize="small" />
              </IconButton>
            </Tooltip>

            <Tooltip title="Sustituir radiografía">
              <span>
                <IconButton
                  aria-label="Sustituir radiografía"
                  size="small"
                  onClick={() => replaceInputRef.current?.click()}
                  disabled={disabled}
                  sx={{
                    ...TOOLBAR_ICON_SX,
                    color: '#93C5FD',
                    borderColor: 'rgba(56, 189, 248, 0.30)',
                  }}
                >
                  <SwapHorizRoundedIcon fontSize="small" />
                </IconButton>
              </span>
            </Tooltip>

            <Tooltip title="Eliminar radiografía seleccionada">
              <span>
                <IconButton
                  aria-label="Eliminar radiografía"
                  size="small"
                  onClick={onRemoveFile}
                  disabled={disabled}
                  sx={{
                    ...TOOLBAR_ICON_SX,
                    color: '#FCA5A5',
                    borderColor: 'rgba(248, 113, 113, 0.30)',
                    '&:hover': {
                      bgcolor: 'rgba(220, 38, 38, 0.22)',
                      borderColor: 'rgba(248, 113, 113, 0.55)',
                      color: '#FECACA',
                    },
                  }}
                >
                  <DeleteOutlineRoundedIcon fontSize="small" />
                </IconButton>
              </span>
            </Tooltip>
          </>
        )}
      </Stack>
    </Stack>
  );

  return (
    <>
      <Paper
        variant="outlined"
        sx={{
          overflow: 'hidden',
          borderRadius: '22px',
          borderColor: 'rgba(56, 189, 248, 0.42)',
          boxShadow: '0 22px 50px -18px rgba(9, 26, 46, 0.62)',
          bgcolor: DESIGN_TOKENS.colors.radiologyCanvas,
        }}
      >
        <label htmlFor="xray-viewer-replace-input" style={{ display: 'none' }}>
          Sustituir archivo de radiografía
        </label>
        <input
          id="xray-viewer-replace-input"
          name="xrayReplaceFile"
          ref={replaceInputRef}
          type="file"
          aria-label="Sustituir archivo de radiografía"
          accept=".jpg,.jpeg,.png,image/jpeg,image/png"
          onChange={handleReplaceInput}
          style={{ display: 'none' }}
          disabled={disabled}
        />

        {renderToolbar(false)}
        {renderCanvas({ xs: 290, sm: 375, md: 435 })}

        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          spacing={1}
          sx={{
            px: 2.25,
            py: 1.35,
            background: 'linear-gradient(90deg, #091A2E 0%, #0F2742 100%)',
            borderTop: '1px solid rgba(56, 189, 248, 0.20)',
            justifyContent: 'space-between',
            alignItems: { xs: 'flex-start', sm: 'center' },
          }}
        >
          <Typography
            variant="caption"
            sx={{ color: '#F8FAFC', fontWeight: 700, wordBreak: 'break-all' }}
          >
            {metadata.name}
          </Typography>
          <Stack direction="row" spacing={1} sx={{ flexShrink: 0, flexWrap: 'wrap' }}>
            <Chip
              size="small"
              label={formatFileSize(metadata.sizeBytes)}
              sx={{
                height: 22,
                fontSize: '0.70rem',
                bgcolor: 'rgba(255, 255, 255, 0.08)',
                color: '#CBD5E1',
                border: '1px solid rgba(148, 163, 184, 0.22)',
              }}
            />
            <Chip
              size="small"
              label={formatDimensions(metadata.width, metadata.height)}
              sx={{
                height: 22,
                fontSize: '0.70rem',
                bgcolor: 'rgba(56, 189, 248, 0.14)',
                color: '#BAE6FD',
                border: '1px solid rgba(56, 189, 248, 0.28)',
              }}
            />
          </Stack>
        </Stack>
      </Paper>

      <Dialog
        open={expandedOpen}
        onClose={() => setExpandedOpen(false)}
        maxWidth="lg"
        fullWidth
        aria-labelledby="expanded-xray-dialog-title"
      >
        <DialogTitle
          id="expanded-xray-dialog-title"
          sx={{
            background: DESIGN_TOKENS.gradients.xrayHeader,
            color: '#FFFFFF',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            py: 1.6,
          }}
        >
          <Typography variant="subtitle1" component="span" sx={{ fontWeight: 700 }}>
            Visor ampliado — {metadata.name}
          </Typography>
          <IconButton
            aria-label="Cerrar vista ampliada"
            onClick={() => setExpandedOpen(false)}
            sx={{
              color: '#FFFFFF',
              bgcolor: 'rgba(255, 255, 255, 0.12)',
              border: '1px solid rgba(255, 255, 255, 0.22)',
            }}
          >
            <CloseRoundedIcon />
          </IconButton>
        </DialogTitle>
        <DialogContent sx={{ p: 0, bgcolor: DESIGN_TOKENS.colors.radiologyCanvas }}>
          {renderToolbar(true)}
          {renderCanvas('72vh')}
        </DialogContent>
      </Dialog>
    </>
  );
}