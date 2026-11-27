export type AgeUnit = 'days' | 'months' | 'years';

export type PopulationGroupId =
  | 'newborn'
  | 'child'
  | 'adolescent'
  | 'adult'
  | 'older_adult';

export interface PopulationProfile {
  group: PopulationGroupId;
  label: string;
  shortLabel: string;
  ageRangeHint: string;
  wholeYears: number;
  isInfantUnder1Year: boolean;
  isUnder2Years: boolean;
  supportsXrayAi: boolean;
  supportsNhanesMl: boolean;
}

export const POPULATION_GROUP_META: Record<
  PopulationGroupId,
  { label: string; shortLabel: string; ageRangeHint: string }
> = {
  newborn: {
    label: 'Recién nacido (0–28 días)',
    shortLabel: 'Recién nacido',
    ageRangeHint: '0 a 28 días',
  },
  child: {
    label: 'Niño (29 días – 11 años)',
    shortLabel: 'Niño',
    ageRangeHint: '29 días a 11 años',
  },
  adolescent: {
    label: 'Adolescente (12–17 años)',
    shortLabel: 'Adolescente',
    ageRangeHint: '12 a 17 años',
  },
  adult: {
    label: 'Adulto (18–59 años)',
    shortLabel: 'Adulto',
    ageRangeHint: '18 a 59 años',
  },
  older_adult: {
    label: 'Adulto mayor (≥ 60 años)',
    shortLabel: 'Adulto mayor',
    ageRangeHint: '60 a 110 años',
  },
};

export interface AgeValidationResult {
  error?: string;
  advisory?: string;
  numericValue?: number;
  profile?: PopulationProfile;
}

export function classifyPopulationFromAge(
  rawValue: string,
  unit: AgeUnit
): AgeValidationResult {
  const trimmed = rawValue.trim();
  if (!trimmed) {
    return {};
  }

  if (!/^\d+$/.test(trimmed)) {
    return { error: 'Ingrese una edad entera igual o mayor a 0 (sin decimales).' };
  }

  const value = Number(trimmed);
  if (unit === 'days' && value > 730) {
    return { error: 'Para edades mayores a 730 días, seleccione meses o años.' };
  }
  if (unit === 'months' && value > 1320) {
    return { error: 'La edad máxima admitida es 110 años (1 320 meses).' };
  }
  if (unit === 'years' && value > 110) {
    return { error: 'La edad admitida va de 0 a 110 años.' };
  }

  let group: PopulationGroupId;
  let wholeYears: number;
  let isInfantUnder1Year = false;
  let isUnder2Years = false;
  let advisory: string | undefined;

  if (unit === 'days') {
    wholeYears = Math.floor(value / 365.25);
    isInfantUnder1Year = value >= 29 && value < 365;
    isUnder2Years = value < 730;
    group = value <= 28 ? 'newborn' : 'child';
  } else if (unit === 'months') {
    wholeYears = Math.floor(value / 12);
    isInfantUnder1Year = value >= 1 && value < 12;
    isUnder2Years = value < 24;
    if (value === 0) {
      group = 'newborn';
      advisory = 'Para mayor precisión neonatal (0–28 días), puede ingresar la edad en días.';
    } else if (value < 144) {
      group = 'child';
    } else if (value < 216) {
      group = 'adolescent';
    } else if (value < 720) {
      group = 'adult';
    } else {
      group = 'older_adult';
    }
  } else {
    wholeYears = value;
    isInfantUnder1Year = value === 0;
    isUnder2Years = value < 2;
    if (value === 0) {
      group = 'child';
      advisory = 'Para recién nacidos (0–28 días) o lactantes (< 1 año), seleccione días o meses.';
    } else if (value < 12) {
      group = 'child';
    } else if (value < 18) {
      group = 'adolescent';
    } else if (value < 60) {
      group = 'adult';
    } else {
      group = 'older_adult';
    }
  }

  if (wholeYears > 80) {
    advisory =
      'Edad superior a 80 años: las reglas deterministas aplican con normalidad; el modelo ML experimental NHANES bloquea extrapolaciones > 80 años.';
  }

  const meta = POPULATION_GROUP_META[group];
  return {
    numericValue: value,
    advisory,
    profile: {
      group,
      label: meta.label,
      shortLabel: meta.shortLabel,
      ageRangeHint: meta.ageRangeHint,
      wholeYears,
      isInfantUnder1Year,
      isUnder2Years,
      supportsXrayAi: group === 'adult' || group === 'older_adult',
      supportsNhanesMl: wholeYears >= 18 && wholeYears <= 80,
    },
  };
}

/** Suggest the best matching verified lab context for an auto-detected population profile. */
export function matchBestLabContext(
  contexts: string[],
  profile: PopulationProfile,
  currentContext: string
): string | null {
  if (contexts.length === 0) return null;
  const preferFemale = currentContext.toLowerCase().includes('femenino');

  const pickBySex = (candidates: string[]): string | null => {
    if (candidates.length === 0) return null;
    const sexMatch = candidates.find((c) =>
      preferFemale ? c.toLowerCase().includes('femenino') : c.toLowerCase().includes('masculino')
    );
    return sexMatch ?? candidates[0];
  };

  if (profile.group === 'newborn') {
    return (
      contexts.find((c) => c.toLowerCase().includes('recién nacido')) ?? null
    );
  }
  if (profile.group === 'child') {
    if (profile.isInfantUnder1Year) {
      const infantCtx = contexts.find((c) => c.toLowerCase().includes('lactante'));
      if (infantCtx) return infantCtx;
    }
    return (
      contexts.find(
        (c) => c.toLowerCase().includes('niño') && !c.toLowerCase().includes('lactante')
      ) ??
      contexts.find((c) => c.toLowerCase().includes('niño')) ??
      null
    );
  }
  if (profile.group === 'adolescent') {
    return pickBySex(contexts.filter((c) => c.toLowerCase().includes('adolescente')));
  }
  if (profile.group === 'older_adult') {
    return pickBySex(contexts.filter((c) => c.toLowerCase().includes('adulto mayor')));
  }
  return pickBySex(
    contexts.filter(
      (c) => c.toLowerCase().includes('adulto') && !c.toLowerCase().includes('mayor')
    )
  );
}
