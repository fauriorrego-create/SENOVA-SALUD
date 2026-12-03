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
): Promise<{ width: number; height: number; isColorPhoto?: boolean }> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      let isColorPhoto = false;
      try {
        const canvas = document.createElement('canvas');
        const maxSide = 160;
        const scale = Math.min(1, maxSide / Math.max(img.naturalWidth || 1, img.naturalHeight || 1));
        canvas.width = Math.max(16, Math.round((img.naturalWidth || 64) * scale));
        canvas.height = Math.max(16, Math.round((img.naturalHeight || 64) * scale));
        const ctx = canvas.getContext('2d');
        if (ctx) {
          ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
          const { data } = ctx.getImageData(0, 0, canvas.width, canvas.height);
          const totalPixels = data.length / 4;
          let chromaGt22 = 0;
          let vividCount = 0;
          let sumRg = 0;
          let sumYb = 0;
          let sumRgSq = 0;
          let sumYbSq = 0;

          for (let i = 0; i < data.length; i += 4) {
            const r = data[i];
            const g = data[i + 1];
            const b = data[i + 2];
            const maxC = Math.max(r, g, b);
            const minC = Math.min(r, g, b);
            const chroma = maxC - minC;
            if (chroma > 22) chromaGt22 += 1;
            const sat = maxC > 0 ? (chroma / maxC) * 255 : 0;
            if (chroma > 35 && sat > 48 && maxC >= 28) vividCount += 1;
            const rg = r - g;
            const yb = 0.5 * (r + g) - b;
            sumRg += rg;
            sumYb += yb;
            sumRgSq += rg * rg;
            sumYbSq += yb * yb;
          }

          if (totalPixels > 0) {
            const meanRg = sumRg / totalPixels;
            const meanYb = sumYb / totalPixels;
            const varRg = Math.max(0, sumRgSq / totalPixels - meanRg * meanRg);
            const varYb = Math.max(0, sumYbSq / totalPixels - meanYb * meanYb);
            const colorfulness =
              Math.sqrt(varRg + varYb) + 0.3 * Math.sqrt(meanRg * meanRg + meanYb * meanYb);
            const fracChroma = chromaGt22 / totalPixels;
            const fracVivid = vividCount / totalPixels;
            if (
              (fracVivid > 0.08 && colorfulness > 26) ||
              (fracChroma > 0.14 && colorfulness > 30)
            ) {
              isColorPhoto = true;
            }
          }
        }
      } catch {
        // Ignore canvas errors in non-DOM/test environments; backend still enforces strict validation
      }

      resolve({ width: img.naturalWidth, height: img.naturalHeight, isColorPhoto });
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
    const { width, height, isColorPhoto } = dimensions;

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

    if (isColorPhoto) {
      return {
        valid: false,
        error:
          'La imagen seleccionada contiene color propio de una fotografía convencional y no corresponde a una radiografía de tórax en escala de grises. Cargue únicamente una radiografía frontal de tórax (PA o AP).',
      };
    }

    return { valid: true, dimensions: { width, height } };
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
