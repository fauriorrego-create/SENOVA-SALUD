import { createTheme } from '@mui/material/styles';
import { DESIGN_TOKENS } from './tokens';

const { colors, shadows } = DESIGN_TOKENS;

export const sanovaTheme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: colors.primaryBlue,
      dark: colors.primaryBlueHover,
      light: colors.skyBlue,
      contrastText: '#FFFFFF',
    },
    secondary: {
      main: colors.medicalTeal,
      dark: colors.medicalTealHover,
      light: colors.emerald,
      contrastText: '#FFFFFF',
    },
    background: {
      default: colors.background,
      paper: colors.surface,
    },
    text: {
      primary: colors.textPrimary,
      secondary: colors.textSecondary,
    },
    divider: colors.border,
    success: {
      main: colors.emerald,
      dark: colors.emeraldDark,
      light: colors.softMint,
    },
    info: {
      main: colors.skyBlue,
      dark: colors.primaryBlue,
      light: colors.skyBlueSoft,
    },
    warning: {
      main: colors.warning,
    },
    error: {
      main: colors.error,
    },
  },
  typography: {
    fontFamily: '"Inter", "Segoe UI", system-ui, -apple-system, sans-serif',
    h1: {
      fontFamily: '"Plus Jakarta Sans", "Inter", sans-serif',
      fontWeight: 800,
      letterSpacing: '-0.03em',
      lineHeight: 1.09,
    },
    h2: {
      fontFamily: '"Plus Jakarta Sans", "Inter", sans-serif',
      fontWeight: 800,
      letterSpacing: '-0.025em',
      lineHeight: 1.16,
    },
    h3: {
      fontFamily: '"Plus Jakarta Sans", "Inter", sans-serif',
      fontWeight: 700,
      letterSpacing: '-0.02em',
      lineHeight: 1.22,
    },
    h4: {
      fontFamily: '"Plus Jakarta Sans", "Inter", sans-serif',
      fontWeight: 700,
      letterSpacing: '-0.015em',
      lineHeight: 1.28,
    },
    h5: {
      fontFamily: '"Plus Jakarta Sans", "Inter", sans-serif',
      fontWeight: 700,
      letterSpacing: '-0.01em',
    },
    h6: {
      fontFamily: '"Plus Jakarta Sans", "Inter", sans-serif',
      fontWeight: 700,
    },
    subtitle1: {
      lineHeight: 1.6,
    },
    body1: {
      lineHeight: 1.65,
    },
    body2: {
      lineHeight: 1.6,
    },
    button: {
      fontFamily: '"Plus Jakarta Sans", "Inter", sans-serif',
      fontWeight: 600,
      textTransform: 'none',
      letterSpacing: '-0.005em',
    },
  },
  shape: {
    borderRadius: 12,
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        '@keyframes sanovaFadeUp': {
          from: { opacity: 0, transform: 'translateY(14px)' },
          to: { opacity: 1, transform: 'translateY(0)' },
        },
        '@keyframes sanovaPulseSoft': {
          '0%, 100%': { opacity: 1, transform: 'scale(1)' },
          '50%': { opacity: 0.72, transform: 'scale(1.08)' },
        },
        '@keyframes sanovaScanLine': {
          '0%': { transform: 'translateY(-18px)', opacity: 0.35 },
          '50%': { transform: 'translateY(24px)', opacity: 0.92 },
          '100%': { transform: 'translateY(-18px)', opacity: 0.35 },
        },
        '@keyframes sanovaFloat': {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-6px)' },
        },
        '@keyframes sanovaBounceSoft': {
          '0%, 100%': { transform: 'translateY(0px)', opacity: 0.72 },
          '50%': { transform: 'translateY(6px)', opacity: 1 },
        },
        ':root': {
          '--sanova-navbar-height': '68px',
          '@media (min-width: 900px)': {
            '--sanova-navbar-height': '76px',
          },
        },
        html: {
          scrollBehavior: 'smooth',
          overflowX: 'clip',
        },
        body: {
          backgroundColor: colors.background,
          color: colors.textPrimary,
          overflowX: 'clip',
          WebkitFontSmoothing: 'antialiased',
          MozOsxFontSmoothing: 'grayscale',
        },
        '.sanova-fade-in': {
          animation: 'sanovaFadeUp 420ms cubic-bezier(0.22, 1, 0.36, 1) both',
        },
        '.sanova-stagger-1': {
          animation: 'sanovaFadeUp 420ms cubic-bezier(0.22, 1, 0.36, 1) 60ms both',
        },
        '.sanova-stagger-2': {
          animation: 'sanovaFadeUp 420ms cubic-bezier(0.22, 1, 0.36, 1) 120ms both',
        },
        '.sanova-stagger-3': {
          animation: 'sanovaFadeUp 420ms cubic-bezier(0.22, 1, 0.36, 1) 180ms both',
        },
        '.sanova-stagger-4': {
          animation: 'sanovaFadeUp 420ms cubic-bezier(0.22, 1, 0.36, 1) 240ms both',
        },
        'a:focus-visible, button:focus-visible': {
          outline: `2.5px solid ${colors.skyBlue}`,
          outlineOffset: '2px',
        },
        '@media (prefers-reduced-motion: reduce)': {
          '*, *::before, *::after': {
            animationDuration: '0.01ms !important',
            animationIterationCount: '1 !important',
            transitionDuration: '0.01ms !important',
            scrollBehavior: 'auto !important',
          },
        },
      },
    },
    MuiButton: {
      defaultProps: {
        disableElevation: true,
      },
      styleOverrides: {
        root: {
          borderRadius: 12,
          paddingInline: 20,
          paddingBlock: 10,
          transition: 'all 200ms cubic-bezier(0.4, 0, 0.2, 1)',
          '&.Mui-disabled': {
            backgroundColor: '#E2E8F0',
            color: '#475569',
            borderColor: '#CBD5E1',
            boxShadow: 'none',
            transform: 'none',
            cursor: 'not-allowed',
          },
        },
        sizeLarge: {
          paddingInline: 26,
          paddingBlock: 12,
          fontSize: '0.975rem',
        },
        contained: {
          '&.MuiButton-colorPrimary': {
            background: `linear-gradient(135deg, ${colors.primaryBlue} 0%, #1D4ED8 58%, #0284C7 100%)`,
            boxShadow: '0 6px 18px -6px rgba(37, 99, 235, 0.42)',
            '&:hover': {
              background: 'linear-gradient(135deg, #1D4ED8 0%, #1E40AF 60%, #0369A1 100%)',
              transform: 'translateY(-2px)',
              boxShadow: shadows.glowBlue,
            },
            '&:active': {
              transform: 'translateY(0)',
            },
          },
          '&.MuiButton-colorSecondary': {
            background: `linear-gradient(135deg, ${colors.medicalTeal} 0%, ${colors.emerald} 100%)`,
            boxShadow: '0 6px 18px -6px rgba(13, 148, 136, 0.42)',
            '&:hover': {
              background: `linear-gradient(135deg, ${colors.medicalTealHover} 0%, ${colors.emeraldDark} 100%)`,
              transform: 'translateY(-2px)',
              boxShadow: shadows.glowTeal,
            },
            '&:active': {
              transform: 'translateY(0)',
            },
          },
          '&.Mui-disabled': {
            background: '#E2E8F0',
            backgroundColor: '#E2E8F0',
            color: '#475569',
            border: '1px solid #CBD5E1',
            boxShadow: 'none',
            transform: 'none',
          },
        },
        outlined: {
          borderWidth: 1.5,
          backgroundColor: 'rgba(255, 255, 255, 0.72)',
          '&:hover': {
            borderWidth: 1.5,
            transform: 'translateY(-1.5px)',
            boxShadow: '0 6px 16px -8px rgba(15, 39, 66, 0.18)',
          },
        },
      },
    },
    MuiCard: {
      defaultProps: {
        elevation: 0,
      },
      styleOverrides: {
        root: {
          borderRadius: 20,
          border: `1px solid ${colors.border}`,
          boxShadow: shadows.card,
          backgroundColor: colors.surface,
          transition: 'border-color 220ms ease, box-shadow 240ms ease, transform 240ms ease',
        },
      },
    },
    MuiPaper: {
      defaultProps: {
        elevation: 0,
      },
      styleOverrides: {
        outlined: {
          borderColor: colors.border,
          borderRadius: 20,
          boxShadow: '0 2px 8px rgba(15, 39, 66, 0.05)',
        },
      },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          backgroundColor: '#FFFFFF',
          transition: 'box-shadow 200ms ease, border-color 200ms ease, background-color 200ms ease',
          '& .MuiOutlinedInput-notchedOutline': {
            borderColor: colors.borderStrong,
            borderWidth: 1.5,
            transition: 'border-color 180ms ease, border-width 180ms ease',
          },
          '&:hover': {
            backgroundColor: '#FFFFFF',
            '& .MuiOutlinedInput-notchedOutline': {
              borderColor: colors.primaryBlue,
            },
          },
          '&.Mui-focused': {
            backgroundColor: '#FFFFFF',
            boxShadow: '0 0 0 4px rgba(37, 99, 235, 0.15)',
            '& .MuiOutlinedInput-notchedOutline': {
              borderColor: colors.primaryBlue,
              borderWidth: 2,
            },
          },
          '&.Mui-error': {
            backgroundColor: '#FFF9F9',
            '&.Mui-focused': {
              boxShadow: '0 0 0 4px rgba(220, 38, 38, 0.13)',
            },
            '& .MuiOutlinedInput-notchedOutline': {
              borderColor: colors.error,
            },
          },
          '&.Mui-disabled': {
            backgroundColor: '#E9EFF6',
            '& .MuiOutlinedInput-notchedOutline': {
              borderColor: '#CBD5E1',
            },
          },
        },
      },
    },
    MuiInputLabel: {
      styleOverrides: {
        root: {
          fontWeight: 600,
          color: colors.textSecondary,
          '&.Mui-focused': {
            color: colors.primaryBlue,
            fontWeight: 700,
          },
        },
      },
    },
    MuiFormHelperText: {
      styleOverrides: {
        root: {
          marginTop: 6,
          lineHeight: 1.45,
          fontWeight: 500,
        },
      },
    },
    MuiMenu: {
      styleOverrides: {
        paper: {
          borderRadius: 14,
          border: `1px solid ${colors.borderStrong}`,
          boxShadow: shadows.elevated,
          marginTop: 6,
        },
      },
    },
    MuiMenuItem: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          marginInline: 6,
          marginBlock: 2,
          fontSize: '0.88rem',
          '&.Mui-selected': {
            backgroundColor: colors.primaryBlueSoft,
            color: colors.deepNavy,
            fontWeight: 700,
            '&:hover': {
              backgroundColor: colors.skyBlueSoft,
            },
          },
        },
      },
    },
    MuiAlert: {
      styleOverrides: {
        root: {
          borderRadius: 14,
          alignItems: 'flex-start',
          borderLeftWidth: 4,
          boxShadow: '0 4px 14px -8px rgba(15, 39, 66, 0.14)',
          animation: 'sanovaFadeUp 260ms cubic-bezier(0.22, 1, 0.36, 1) both',
        },
        outlined: {
          '&.MuiAlert-colorInfo': {
            backgroundColor: '#EDF6FF',
            borderColor: 'rgba(37, 99, 235, 0.28)',
            borderLeftColor: colors.primaryBlue,
            color: colors.deepNavy,
            '& .MuiAlert-icon': { color: colors.primaryBlue },
          },
          '&.MuiAlert-colorSuccess': {
            backgroundColor: '#EBFDF5',
            borderColor: 'rgba(16, 185, 129, 0.34)',
            borderLeftColor: colors.emerald,
            color: colors.deepNavy,
            '& .MuiAlert-icon': { color: colors.emeraldDark },
          },
          '&.MuiAlert-colorWarning': {
            backgroundColor: '#FFFBEB',
            borderColor: 'rgba(180, 83, 9, 0.30)',
            borderLeftColor: colors.warning,
            color: '#78350F',
            '& .MuiAlert-icon': { color: colors.warning },
          },
          '&.MuiAlert-colorError': {
            backgroundColor: '#FEF2F2',
            borderColor: 'rgba(220, 38, 38, 0.30)',
            borderLeftColor: colors.error,
            color: '#7F1D1D',
            '& .MuiAlert-icon': { color: colors.error },
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          fontWeight: 600,
          borderRadius: 999,
          maxWidth: '100%',
          transition: 'all 180ms ease',
        },
      },
    },
    MuiLinearProgress: {
      styleOverrides: {
        root: {
          borderRadius: 999,
          backgroundColor: 'rgba(37, 99, 235, 0.14)',
        },
        bar: {
          borderRadius: 999,
          backgroundImage: 'linear-gradient(90deg, #2563EB 0%, #38BDF8 55%, #10B981 100%)',
        },
      },
    },
    MuiTooltip: {
      defaultProps: {
        arrow: true,
      },
      styleOverrides: {
        tooltip: {
          backgroundColor: colors.deepNavy,
          border: '1px solid rgba(56, 189, 248, 0.34)',
          boxShadow: '0 10px 26px -8px rgba(7, 19, 36, 0.55)',
          fontSize: '0.78rem',
          lineHeight: 1.45,
          borderRadius: 10,
          padding: '8px 12px',
          maxWidth: 290,
        },
        arrow: {
          color: colors.deepNavy,
        },
      },
    },
    MuiDialog: {
      styleOverrides: {
        paper: {
          borderRadius: 22,
          border: `1px solid rgba(56, 189, 248, 0.30)`,
          boxShadow: shadows.elevated,
        },
      },
    },
  },
});
