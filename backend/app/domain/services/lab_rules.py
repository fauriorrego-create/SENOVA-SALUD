from datetime import datetime, timezone
import math

from app.domain.entities.lab import (
    LabAnalysisResult,
    LabParameter,
    LabParameterAnalysisResult,
    LabParameterInput,
    LabTest,
    LabValueClassification,
    ReferenceRange,
)
from app.domain.exceptions.domain_exceptions import InvalidInputError
from app.domain.services.population_group import (
    PopulationGroup,
    ResolvedAgeProfile,
    resolve_age_profile,
)

MEDICAL_DISCLAIMER = (
    "Sanova ofrece resultados exclusivamente orientativos con fines académicos. "
    "No constituye un diagnóstico médico definitivo ni sustituye la valoración "
    "de un profesional de la salud."
)

ADULT_AGE_MIN = 18
ADULT_AGE_MAX = 110
NHANES_AGE_TOP_CODE = 80


def select_reference_range(
    parameter: LabParameter,
    context: str | None,
) -> ReferenceRange | None:
    """Select the contextualized reference range matching the requested clinical context.

    Never silently falls back to another population, sex, or fasting context (RN-009).
    """

    if not parameter.reference_ranges:
        return None
    if context and context.strip():
        normalized_context = context.strip().lower()
        for ref in parameter.reference_ranges:
            if ref.context.strip().lower() == normalized_context:
                return ref
        return None
    if len(parameter.reference_ranges) == 1:
        return parameter.reference_ranges[0]
    return None


def _format_interval_label(reference_range: ReferenceRange, unit: str) -> str:
    if reference_range.min_value is None:
        return f"< {reference_range.max_value:g} {unit}"
    return f"{reference_range.min_value:g} – {reference_range.max_value:g} {unit}"


def classify_lab_value(
    value: float,
    reference_range: ReferenceRange | None,
    unit: str,
    context_label: str | None = None,
) -> tuple[LabValueClassification, str]:
    """Classify a numeric clinical measurement against a verified reference interval."""

    if reference_range is None:
        ctx_text = f" para {context_label}" if context_label else " para este contexto poblacional"
        return (
            LabValueClassification.INDETERMINATE,
            f"No se dispone de un intervalo de referencia verificado{ctx_text}. "
            "Sanova no inventa rangos clínicos; consulte los valores de referencia de su laboratorio.",
        )

    interval_label = _format_interval_label(reference_range, unit)
    note_suffix = (
        f" ({reference_range.methodology_note})" if reference_range.methodology_note else ""
    )

    if reference_range.min_value is not None and value < reference_range.min_value:
        return (
            LabValueClassification.LOW,
            f"Valor por debajo del rango de referencia orientativo ({interval_label}){note_suffix}.",
        )

    if reference_range.min_value is None:
        if value >= reference_range.max_value:
            return (
                LabValueClassification.HIGH,
                f"Valor igual o superior al límite de referencia orientativo ({interval_label}){note_suffix}.",
            )
        return (
            LabValueClassification.NORMAL,
            f"Valor dentro del rango deseable orientativo ({interval_label}){note_suffix}.",
        )

    if value > reference_range.max_value:
        return (
            LabValueClassification.HIGH,
            f"Valor por encima del rango de referencia orientativo ({interval_label}){note_suffix}.",
        )

    return (
        LabValueClassification.NORMAL,
        f"Valor dentro del rango de referencia orientativo ({interval_label}){note_suffix}.",
    )


def _infer_population_from_context(context: str | None) -> tuple[str | None, str | None]:
    if not context:
        return None, None
    lower = context.strip().lower()
    if "recién nacido" in lower or "recien nacido" in lower or "neonato" in lower:
        return PopulationGroup.NEWBORN.value, "Recién nacido (0–28 días)"
    if "lactante" in lower or "niño" in lower or "nino" in lower:
        return PopulationGroup.CHILD.value, "Niño (29 días – 11 años)"
    if "adolescente" in lower:
        return PopulationGroup.ADOLESCENT.value, "Adolescente (12–17 años)"
    if "adulto mayor" in lower:
        return PopulationGroup.OLDER_ADULT.value, "Adulto mayor (≥ 60 años)"
    if "adulto" in lower:
        return PopulationGroup.ADULT.value, "Adulto (18–59 años)"
    return None, None


def evaluate_lab_results(
    test: LabTest,
    context: str | None,
    inputs: list[LabParameterInput],
    method_version: str = "verified-rules-v1",
    age_years: int | None = None,
    age_value: int | None = None,
    age_unit: str | None = None,
) -> LabAnalysisResult:
    """Validate units, context, temporary multi-population age, and required fields, then evaluate verified intervals."""

    if not inputs:
        raise InvalidInputError(
            "Debe proporcionar al menos un parámetro de laboratorio para el análisis."
        )

    validation_errors: list[dict[str, object]] = []
    age_profile: ResolvedAgeProfile | None = None

    # Validate age: if explicit multi-unit age_value/age_unit is supplied, support 0-110 across all 5 groups;
    # if only legacy `age_years` is supplied without a pediatric context, preserve existing validation bounds cleanly.
    if age_value is not None:
        try:
            age_profile = resolve_age_profile(age_value=age_value, age_unit=age_unit or "years")
        except InvalidInputError as exc:
            if isinstance(exc.details, list):
                validation_errors.extend(exc.details)
            else:
                validation_errors.append({"field": "ageValue", "message": exc.message})
    elif age_years is not None:
        if isinstance(age_years, bool) or not isinstance(age_years, int):
            validation_errors.append(
                {
                    "field": "ageYears",
                    "message": "La edad debe ser un número entero en años.",
                }
            )
        elif age_years < 0 or age_years > ADULT_AGE_MAX:
            validation_errors.append(
                {
                    "field": "ageYears",
                    "message": f"La edad temporal debe estar entre 0 y {ADULT_AGE_MAX} años.",
                }
            )
        else:
            # Preserve adult-context guard: if user selected an adult context with legacy age_years < 18, flag mismatch
            inferred_ctx_group, _ = _infer_population_from_context(context)
            if (
                age_years < ADULT_AGE_MIN
                and inferred_ctx_group in {PopulationGroup.ADULT.value, PopulationGroup.OLDER_ADULT.value}
            ):
                validation_errors.append(
                    {
                        "field": "ageYears",
                        "message": (
                            f"La edad temporal ({age_years} años) no corresponde al contexto adulto seleccionado "
                            f"({ADULT_AGE_MIN} a {ADULT_AGE_MAX} años). Seleccione el contexto pediátrico o adolescente correspondiente."
                        ),
                    }
                )
            else:
                age_profile = resolve_age_profile(legacy_age_years=age_years)

    if test.contexts:
        allowed_contexts_map = {ctx.strip().lower(): ctx for ctx in test.contexts}
        if not context or not context.strip():
            if len(test.contexts) > 1:
                validation_errors.append(
                    {
                        "field": "context",
                        "message": (
                            "Debe seleccionar un contexto de referencia aplicable. "
                            f"Contextos disponibles: {', '.join(test.contexts)}."
                        ),
                    }
                )
        elif context.strip().lower() not in allowed_contexts_map:
            validation_errors.append(
                {
                    "field": "context",
                    "message": (
                        f"El contexto '{context}' no es compatible con la prueba seleccionada. "
                        f"Contextos disponibles: {', '.join(test.contexts)}."
                    ),
                }
            )

    parameters_by_id = {param.id: param for param in test.parameters}
    inputs_by_id: dict[int, LabParameterInput] = {}

    for item in inputs:
        if item.parameter_id not in parameters_by_id:
            validation_errors.append(
                {
                    "field": f"parameters.{item.parameter_id}",
                    "message": "El parámetro indicado no pertenece a la prueba seleccionada.",
                }
            )
            continue

        param = parameters_by_id[item.parameter_id]
        if not math.isfinite(item.value):
            validation_errors.append(
                {
                    "field": param.name,
                    "message": "El valor numérico ingresado no es válido.",
                }
            )
            continue

        if not param.allow_negative and item.value < 0:
            validation_errors.append(
                {
                    "field": param.name,
                    "message": "Este parámetro no admite valores negativos.",
                }
            )
            continue

        allowed_units = param.allowed_units if param.allowed_units else (param.unit,)
        if item.unit.strip() not in allowed_units:
            validation_errors.append(
                {
                    "field": param.name,
                    "message": (
                        f"Unidad incompatible ('{item.unit}'). "
                        f"Unidades admitidas: {', '.join(allowed_units)}."
                    ),
                }
            )
            continue

        inputs_by_id[item.parameter_id] = item

    for param in test.parameters:
        if param.required and param.id not in inputs_by_id:
            validation_errors.append(
                {
                    "field": param.name,
                    "message": f"El parámetro obligatorio '{param.name}' no fue ingresado.",
                }
            )

    if validation_errors:
        raise InvalidInputError(
            "Los resultados ingresados presentan errores de validación.",
            details=validation_errors,
        )

    evaluated: list[LabParameterAnalysisResult] = []
    elevated_names: list[str] = []
    low_names: list[str] = []
    indeterminate_names: list[str] = []

    for param in test.parameters:
        submitted = inputs_by_id.get(param.id)
        if submitted is None:
            continue

        ref = select_reference_range(param, context)
        classification, observation = classify_lab_value(
            value=submitted.value,
            reference_range=ref,
            unit=submitted.unit,
            context_label=context,
        )

        if classification == LabValueClassification.HIGH:
            elevated_names.append(param.name)
        elif classification == LabValueClassification.LOW:
            low_names.append(param.name)
        elif classification == LabValueClassification.INDETERMINATE:
            indeterminate_names.append(param.name)

        evaluated.append(
            LabParameterAnalysisResult(
                parameter_id=param.id,
                parameter_name=param.name,
                entered_value=submitted.value,
                unit=submitted.unit,
                reference_min=ref.min_value if ref else None,
                reference_max=ref.max_value if ref else None,
                reference_context=ref.context if ref else context,
                reference_source=ref.source if ref else None,
                classification=classification,
                observation=observation,
            )
        )

    observations: list[str] = []
    if low_names:
        observations.append(
            f"Se identificaron valores por debajo del rango de referencia aplicable en: {', '.join(low_names)}."
        )
    if elevated_names:
        observations.append(
            f"Se identificaron valores por encima del rango de referencia aplicable en: {', '.join(elevated_names)}."
        )
    if indeterminate_names:
        observations.append(
            f"Sin intervalo de referencia verificado disponible para este grupo poblacional en: {', '.join(indeterminate_names)}."
        )
    if not low_names and not elevated_names and not indeterminate_names:
        observations.append(
            "Todos los parámetros analizados se encuentran dentro de los intervalos de referencia verificados aplicables."
        )

    if age_profile is not None:
        pop_group = age_profile.population_group.value
        pop_label = age_profile.population_label
    else:
        pop_group, pop_label = _infer_population_from_context(context)

    pop_suffix = f" ({pop_label})" if pop_label else ""
    summary = (
        f"Se evaluaron {len(evaluated)} parámetros correspondientes a {test.name}{pop_suffix} "
        f"mediante comparación con intervalos de referencia verificados."
    )

    limitations_list = [
        "Los intervalos de referencia poblacionales (p. ej. hemograma y creatinina) reflejan distribuciones de referencia según grupo etario y sexo, y varían por laboratorio, método analítico y altitud.",
        "Los límites de decisión clínica (p. ej. glucosa en ayunas ADA, colesterol total y triglicéridos NCEP ATP III / NHLBI pediátrico) son umbrales orientativos que requieren confirmación profesional.",
        "Esta comparación mediante reglas deterministas es estrictamente orientativa, opera independientemente de modelos de Machine Learning y no sustituye el diagnóstico ni el criterio de un profesional de la salud.",
    ]
    if pop_group in {
        PopulationGroup.NEWBORN.value,
        PopulationGroup.CHILD.value,
        PopulationGroup.ADOLESCENT.value,
    }:
        limitations_list.append(
            "Población neonatal, infantil o adolescente: el modelo experimental de Machine Learning (NHANES) está restringido a adultos de 18 a 80 años y no se extrapola a menores de edad."
        )
    if age_profile is not None and age_profile.whole_years > NHANES_AGE_TOP_CODE:
        limitations_list.append(
            "La edad ingresada supera los 80 años (límite de censura de CDC NHANES). "
            "Las reglas deterministas aplican con normalidad; el modelo ML complementario no extrapolará por encima de 80 años."
        )
    if indeterminate_names:
        limitations_list.append(
            "Cuando no existe un rango de referencia clínico verificado para la población seleccionada, Sanova informa explícitamente su indisponibilidad sin inventar límites."
        )

    return LabAnalysisResult(
        test_name=test.name,
        context=context,
        summary=summary,
        parameters=tuple(evaluated),
        observations=tuple(observations),
        limitations=tuple(limitations_list),
        method_version=method_version,
        disclaimer=MEDICAL_DISCLAIMER,
        analyzed_at=datetime.now(timezone.utc),
        population_group=pop_group,
        population_group_label=pop_label,
    )
