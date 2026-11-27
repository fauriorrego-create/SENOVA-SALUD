"""Domain classification of the 5 authorized population groups from temporary age inputs.

Age inputs are processed strictly in memory (never stored or logged) and converted to an
exact clinical population group following WHO / AAP / NIH / Colombia Ley 1251 boundaries:
- newborn: 0 to 28 days
- child: 29 days to < 12 years (internally distinguishing infants 1-11 months vs 1-11 years)
- adolescent: 12 to 17 years
- adult: 18 to 59 years
- older_adult: 60 to 110 years
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from app.domain.exceptions.domain_exceptions import InvalidInputError

MAX_AGE_YEARS = 110
MAX_AGE_MONTHS = MAX_AGE_YEARS * 12
MAX_AGE_DAYS = 365 * 2  # Allow up to 2 years entered in days for neonates/infants


class AgeUnit(StrEnum):
    DAYS = "days"
    MONTHS = "months"
    YEARS = "years"


class PopulationGroup(StrEnum):
    NEWBORN = "newborn"
    CHILD = "child"
    ADOLESCENT = "adolescent"
    ADULT = "adult"
    OLDER_ADULT = "older_adult"


POPULATION_GROUP_LABELS_ES: dict[PopulationGroup, str] = {
    PopulationGroup.NEWBORN: "Recién nacido (0–28 días)",
    PopulationGroup.CHILD: "Niño (29 días – 11 años)",
    PopulationGroup.ADOLESCENT: "Adolescente (12–17 años)",
    PopulationGroup.ADULT: "Adulto (18–59 años)",
    PopulationGroup.OLDER_ADULT: "Adulto mayor (≥ 60 años)",
}

ADULT_XRAY_SUPPORTED_GROUPS: tuple[PopulationGroup, ...] = (
    PopulationGroup.ADULT,
    PopulationGroup.OLDER_ADULT,
)


@dataclass(frozen=True, slots=True)
class ResolvedAgeProfile:
    """Normalized temporary age representation and derived clinical population group."""

    age_value: int
    age_unit: AgeUnit
    approximate_years: float
    whole_years: int
    population_group: PopulationGroup
    population_label: str
    is_infant_under_1_year: bool
    is_under_2_years: bool


def resolve_age_profile(
    age_value: int | None = None,
    age_unit: str | AgeUnit | None = None,
    legacy_age_years: int | None = None,
) -> ResolvedAgeProfile | None:
    """Validate temporary age input (days/months/years) and classify into one of 5 groups."""

    if age_value is None and legacy_age_years is None:
        return None

    if age_value is None and legacy_age_years is not None:
        raw_value = legacy_age_years
        raw_unit: str | AgeUnit = AgeUnit.YEARS
    else:
        raw_value = age_value  # type: ignore[assignment]
        raw_unit = age_unit if age_unit is not None else AgeUnit.YEARS

    if isinstance(raw_value, bool) or not isinstance(raw_value, int):
        raise InvalidInputError(
            "La edad ingresada presenta errores de validación.",
            details=[{"field": "ageValue", "message": "La edad debe ser un número entero."}],
        )

    try:
        unit = AgeUnit(str(raw_unit).strip().lower())
    except ValueError as exc:
        raise InvalidInputError(
            "La unidad de edad no es válida.",
            details=[
                {
                    "field": "ageUnit",
                    "message": "La unidad de edad debe ser 'days' (días), 'months' (meses) o 'years' (años).",
                }
            ],
        ) from exc

    if raw_value < 0:
        raise InvalidInputError(
            "La edad no puede ser negativa.",
            details=[{"field": "ageValue", "message": "Ingrese una edad igual o mayor a 0."}],
        )

    if unit == AgeUnit.DAYS:
        if raw_value > MAX_AGE_DAYS:
            raise InvalidInputError(
                "Edad en días fuera de rango.",
                details=[
                    {
                        "field": "ageValue",
                        "message": f"Para edades mayores a {MAX_AGE_DAYS} días, seleccione meses o años.",
                    }
                ],
            )
        approx_years = raw_value / 365.25
        whole_years = int(raw_value // 365.25)
        is_infant = 29 <= raw_value < 365
        is_under_2 = raw_value < 730
        if raw_value <= 28:
            group = PopulationGroup.NEWBORN
        else:
            group = PopulationGroup.CHILD
    elif unit == AgeUnit.MONTHS:
        if raw_value > MAX_AGE_MONTHS:
            raise InvalidInputError(
                "Edad en meses fuera de rango.",
                details=[
                    {
                        "field": "ageValue",
                        "message": f"La edad máxima admitida es {MAX_AGE_YEARS} años ({MAX_AGE_MONTHS} meses).",
                    }
                ],
            )
        approx_years = raw_value / 12.0
        whole_years = raw_value // 12
        is_infant = 1 <= raw_value < 12
        is_under_2 = raw_value < 24
        if raw_value == 0:
            group = PopulationGroup.NEWBORN
        elif raw_value < 144:  # < 12 years
            group = PopulationGroup.CHILD
        elif raw_value < 216:  # 12 to < 18 years
            group = PopulationGroup.ADOLESCENT
        elif raw_value < 720:  # 18 to < 60 years
            group = PopulationGroup.ADULT
        else:
            group = PopulationGroup.OLDER_ADULT
    else:  # YEARS
        if raw_value > MAX_AGE_YEARS:
            raise InvalidInputError(
                "Edad en años fuera de rango.",
                details=[
                    {
                        "field": "ageValue",
                        "message": f"La edad admitida va de 0 a {MAX_AGE_YEARS} años.",
                    }
                ],
            )
        approx_years = float(raw_value)
        whole_years = raw_value
        is_infant = raw_value == 0
        is_under_2 = raw_value < 2
        if raw_value == 0:
            # 0 years is infant/newborn; prompt users to use days/months for precision, classify as child (<1y) unless days<=28
            group = PopulationGroup.CHILD
        elif raw_value < 12:
            group = PopulationGroup.CHILD
        elif raw_value < 18:
            group = PopulationGroup.ADOLESCENT
        elif raw_value < 60:
            group = PopulationGroup.ADULT
        else:
            group = PopulationGroup.OLDER_ADULT

    return ResolvedAgeProfile(
        age_value=raw_value,
        age_unit=unit,
        approximate_years=round(approx_years, 4),
        whole_years=whole_years,
        population_group=group,
        population_label=POPULATION_GROUP_LABELS_ES[group],
        is_infant_under_1_year=is_infant,
        is_under_2_years=is_under_2,
    )
