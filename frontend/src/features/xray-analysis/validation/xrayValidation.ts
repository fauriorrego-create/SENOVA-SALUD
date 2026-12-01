export const XRAY_VALIDATION_RULES = {
  ALLOWED_MIME_TYPES: [
    'image/jpeg',
    'image/jpg',
    'image/pjpeg',
    'image/png',
    'image/x-png',
  ] as const,
  FALLBACK_EMPTY_MIME_TYPES: ['', 'application/octet-stream'] as const,
  ALLOWED_EXTENSIONS: ['.jpg', '.jpeg', '.png'] as const,
  MAX_SIZE_BYTES: 10 * 1024 * 1024, // 10 MB
  MIN_DIMENSION_PX: 64,
  MAX_DIMENSION_PX: 8192,
} as const;

export interface XrayFileValidationResult {
  valid: boolean;
  error?: string;
  dimensions?: {
    width: number;
    height: number;
  };
}

function hasAllowedExtension(fileName: string): boolean {
  const lower = fileName.toLowerCase();
  return XRAY_VALIDATION_RULES.ALLOWED_EXTENSIONS.some((ext) => lower.endsWith(ext));
}

export function validateXrayFileBasics(file: File): XrayFileValidationResult {
  if (!file) {
    return { valid: false, error: 'No se seleccionó ningún archivo.' };
  }

  if (file.size === 0) {
    return {
      valid: false,
      error: 'El archivo seleccionado está vacío. Cargue una imagen radiográfica válida.',
    };
  }

  const normalizedMime = (file.type || '').trim().toLowerCase();
  const mimeAllowed =
    (XRAY_VALIDATION_RULES.ALLOWED_MIME_TYPES as readonly string[]).includes(normalizedMime) ||
    (XRAY_VALIDATION_RULES.FALLBACK_EMPTY_MIME_TYPES as readonly string[]).includes(normalizedMime);
  if (!mimeAllowed || !hasAllowedExtension(file.name)) {
    return {
      valid: false,
      error:
        'Formato no admitido. Seleccione únicamente imágenes radiográficas en formato JPG o PNG.',
    };
  }

  if (file.size > XRAY_VALIDATION_RULES.MAX_SIZE_BYTES) {
    return {
      valid: false,
      error:
        'El archivo supera el límite máximo permitido de 10 MB. Seleccione una imagen de menor tamaño.',
    };
  }

  return { valid: true };
}

export function readImageDimensions(
  objectUrl: string
): Promise<{ width: number; height: number }> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      resolve({ width: img.naturalWidth, height: img.naturalHeight });
    };
    img.onerror = () => {
      reject(
        new Error(
          'No fue posible leer la imagen seleccionada. Verifique que el archivo no esté corrupto.'
        )
      );
    };
    img.src = objectUrl;
  });
}

export async function validateXrayFile(
  file: File,
  objectUrl: string
): Promise<XrayFileValidationResult> {
  const basic = validateXrayFileBasics(file);
  if (!basic.valid) {
    return basic;
  }

  try {
    const dimensions = await readImageDimensions(objectUrl);
    const { width, height } = dimensions;

    if (
      width < XRAY_VALIDATION_RULES.MIN_DIMENSION_PX ||
      height < XRAY_VALIDATION_RULES.MIN_DIMENSION_PX
    ) {
      return {
        valid: false,
        error: `La resolución de la imagen (${width} × ${height} px) es demasiado baja. El mínimo permitido es ${XRAY_VALIDATION_RULES.MIN_DIMENSION_PX} × ${XRAY_VALIDATION_RULES.MIN_DIMENSION_PX} px.`,
      };
    }

    if (
      width > XRAY_VALIDATION_RULES.MAX_DIMENSION_PX ||
      height > XRAY_VALIDATION_RULES.MAX_DIMENSION_PX
    ) {
      return {
        valid: false,
        error: `La resolución de la imagen (${width} × ${height} px) supera el máximo admitido de ${XRAY_VALIDATION_RULES.MAX_DIMENSION_PX} × ${XRAY_VALIDATION_RULES.MAX_DIMENSION_PX} px.`,
      };
    }

    return { valid: true, dimensions };
  } catch (err) {
    return {
      valid: false,
      error:
        err instanceof Error
          ? err.message
          : 'No fue posible validar la integridad de la imagen cargada.',
    };
  }
}
