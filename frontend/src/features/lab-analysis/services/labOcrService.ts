/**
 * Client-side WebAssembly OCR helper using open-source Tesseract.js.
 *
 * Runs strictly in the user's browser (zero server RAM overhead and zero external AI APIs)
 * solely to convert an uploaded photo/screenshot of a laboratory report into raw text,
 * which is then sent to the Sanova backend for authoritative clinical parsing & normalization.
 */

export async function extractTextFromLabImage(
  file: File,
  onProgress?: (percent: number, stageLabel: string) => void
): Promise<string> {
  onProgress?.(5, 'Preparando motor OCR local...');

  const Tesseract = await import('tesseract.js');
  const recognize = Tesseract.recognize ?? Tesseract.default?.recognize;
  if (typeof recognize !== 'function') {
    throw new Error('No fue posible inicializar el motor de lectura OCR en este navegador.');
  }

  const runOcr = async (lang: string): Promise<string> => {
    const result = await recognize(file, lang, {
      logger: (info) => {
        if (!onProgress) return;
        const pct = Math.min(99, Math.max(5, Math.round((info.progress ?? 0) * 100)));
        if (info.status === 'recognizing text') {
          onProgress(pct, `Reconociendo texto del examen (OCR local)... ${pct}%`);
        } else if (info.status?.includes('loading')) {
          onProgress(Math.min(35, pct), 'Cargando diccionario OCR clínico (español/inglés)...');
        }
      },
    });
    return result?.data?.text ?? '';
  };

  try {
    const text = await runOcr('spa+eng');
    if (text.trim().length >= 6) {
      return text;
    }
  } catch {
    // Fallback to English-only model if bilingual download fails on restricted networks
  }

  try {
    const fallbackText = await runOcr('eng');
    if (fallbackText.trim().length >= 6) {
      return fallbackText;
    }
  } catch {
    // Handled below
  }

  throw new Error(
    'No fue posible extraer texto legible desde la imagen cargada. Asegúrese de que la foto del examen esté enfocada, bien iluminada o suba el archivo PDF original.'
  );
}
