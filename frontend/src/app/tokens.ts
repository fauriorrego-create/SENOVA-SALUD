export const DESIGN_TOKENS = {
  colors: {
    // Paleta oficial obligatoria Sanova (sector salud + IA)
    deepNavy: '#0F2742',
    deepNavyLight: '#173A61',
    deepNavyDark: '#091A2E',
    primaryBlue: '#2563EB',
    primaryBlueHover: '#1D4ED8',
    primaryBlueSoft: '#EFF6FF',
    skyBlue: '#38BDF8',
    skyBlueSoft: '#E0F2FE',
    emerald: '#10B981',
    emeraldDark: '#059669',
    softMint: '#D1FAE5',
    medicalTeal: '#0D9488',
    medicalTealHover: '#0F766E',
    medicalTealSoft: '#ECFDF5',
    lightTurquoise: '#38BDF8',
    background: '#F1F5F9',
    surface: '#FFFFFF',
    surfaceSubtle: '#F4F8FC',
    surfaceBlueTint: '#EEF5FF',
    surfaceMintTint: '#E9FAF3',
    radiologyCanvas: '#071324',
    textPrimary: '#0F172A',
    textSecondary: '#475569',
    border: '#DCE6F2',
    borderStrong: '#C5D5E8',
    // Estados semánticos conservados para validación y disponibilidad
    success: '#059669',
    successSoft: '#D1FAE5',
    warning: '#B45309',
    warningSoft: '#FEF3C7',
    error: '#DC2626',
    errorSoft: '#FEE2E2',
  },
  gradients: {
    hero: 'radial-gradient(circle at 12% 18%, rgba(56, 189, 248, 0.28), transparent 42%), radial-gradient(circle at 86% 18%, rgba(16, 185, 129, 0.28), transparent 44%), radial-gradient(circle at 52% 95%, rgba(37, 99, 235, 0.24), transparent 46%), linear-gradient(155deg, #0F2742 0%, #103255 50%, #0A3C4B 100%)',
    darkSection:
      'radial-gradient(circle at 14% 20%, rgba(37, 99, 235, 0.26), transparent 44%), radial-gradient(circle at 88% 82%, rgba(16, 185, 129, 0.24), transparent 42%), radial-gradient(circle at 55% 10%, rgba(56, 189, 248, 0.14), transparent 40%), linear-gradient(150deg, #0F2742 0%, #0D2948 52%, #0B3A4B 100%)',
    canvasBlueWash:
      'radial-gradient(circle at 6% 14%, rgba(56, 189, 248, 0.16), transparent 36%), radial-gradient(circle at 94% 86%, rgba(16, 185, 129, 0.14), transparent 38%), linear-gradient(180deg, #E7F0FD 0%, #F1F5F9 52%, #E8F8F2 100%)',
    canvasMintWash:
      'radial-gradient(circle at 90% 14%, rgba(16, 185, 129, 0.20), transparent 42%), radial-gradient(circle at 10% 85%, rgba(56, 189, 248, 0.16), transparent 40%), linear-gradient(160deg, #E2F8F0 0%, #EFF6FA 54%, #E6F1FD 100%)',
    canvasTechWash:
      'radial-gradient(circle at 88% 12%, rgba(37, 99, 235, 0.12), transparent 36%), radial-gradient(circle at 10% 84%, rgba(13, 148, 136, 0.14), transparent 40%), linear-gradient(180deg, #EAF1FB 0%, #F1F5F9 52%, #E5F6F2 100%)',
    canvasXrayWorkspace:
      'radial-gradient(circle at 6% 6%, rgba(37, 99, 235, 0.11), transparent 34%), radial-gradient(circle at 94% 40%, rgba(56, 189, 248, 0.12), transparent 38%), linear-gradient(180deg, #E2ECF9 0%, #EDF3FA 48%, #EBF3F9 100%)',
    canvasLabWorkspace:
      'radial-gradient(circle at 8% 6%, rgba(13, 148, 136, 0.12), transparent 35%), radial-gradient(circle at 94% 38%, rgba(16, 185, 129, 0.14), transparent 40%), linear-gradient(180deg, #DFF5EE 0%, #ECF7F4 48%, #E8F2FC 100%)',
    xrayHeader:
      'radial-gradient(circle at 84% 18%, rgba(56, 189, 248, 0.30), transparent 44%), radial-gradient(circle at 14% 88%, rgba(37, 99, 235, 0.32), transparent 46%), linear-gradient(135deg, #0F2742 0%, #153963 58%, #0E3E66 100%)',
    labHeader:
      'radial-gradient(circle at 84% 18%, rgba(16, 185, 129, 0.32), transparent 44%), radial-gradient(circle at 14% 85%, rgba(13, 148, 136, 0.28), transparent 46%), linear-gradient(135deg, #0F2742 0%, #0F3E50 56%, #0D5D56 100%)',
    ctaBanner:
      'radial-gradient(circle at 90% 15%, rgba(209, 250, 229, 0.22), transparent 40%), radial-gradient(circle at 12% 88%, rgba(56, 189, 248, 0.24), transparent 42%), linear-gradient(135deg, #0F2742 0%, #1E4FD6 48%, #0D9488 100%)',
    cardBlueSurface: 'linear-gradient(180deg, #FFFFFF 0%, #F3F8FF 100%)',
    cardTealSurface: 'linear-gradient(180deg, #FFFFFF 0%, #EFFCF6 100%)',
    accentText: 'linear-gradient(90deg, #38BDF8 0%, #10B981 100%)',
    spectrumLine: 'linear-gradient(90deg, #0F2742 0%, #2563EB 35%, #38BDF8 68%, #10B981 100%)',
    surfaceTint: 'linear-gradient(180deg, #FFFFFF 0%, #F4F8FC 100%)',
  },
  shadows: {
    card: '0 2px 6px rgba(15, 39, 66, 0.05), 0 14px 32px -16px rgba(15, 39, 66, 0.16)',
    cardHover:
      '0 10px 24px -8px rgba(15, 39, 66, 0.12), 0 26px 48px -18px rgba(15, 39, 66, 0.24)',
    elevated: '0 20px 46px -16px rgba(15, 39, 66, 0.30)',
    glowBlue: '0 12px 30px -8px rgba(37, 99, 235, 0.48)',
    glowTeal: '0 12px 30px -8px rgba(13, 148, 136, 0.46)',
    innerSoft: 'inset 0 1px 0 rgba(255, 255, 255, 0.85)',
  },
  layout: {
    navbarHeightMobile: 68,
    navbarHeightDesktop: 76,
  },
  radii: {
    sm: 8,
    md: 12,
    lg: 16,
    xl: 22,
    pill: 9999,
  },
} as const;
