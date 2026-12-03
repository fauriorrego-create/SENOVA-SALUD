"""Pure-domain clinical laboratory document parser for automatic form completion.

Parses raw text extracted from PDF, TXT/CSV, or client-side OCR of laboratory reports
(Spanish Colombian nomenclature + English medical abbreviations), normalizing common
clinical units (e.g., `/mm3` -> `×10³/µL`, `mmol/L` -> `mg/dL`, `µmol/L` -> `mg/dL`)
and mapping exclusively to authorized catalog tests/parameters without persisting PII.
"""

from __future__ import annotations

import math
import re
import unicodedata

from app.domain.entities.lab import (
    ExtractedLabParameter,
    LabDocumentExtractionResult,
    LabParameter,
    LabTest,
)
from app.domain.exceptions.domain_exceptions import InvalidInputError
from app.domain.services.population_group import (
    PopulationGroup,
    ResolvedAgeProfile,
    resolve_age_profile,
)


def _fold_text(text: str) -> str:
    """Lowercase and strip accents while keeping punctuation/digits intact."""

    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return stripped.lower()


# Canonical parameter specifications keyed by normalized parameter name / semantic key
_PARAMETER_SPECS: tuple[dict[str, object], ...] = (
    {
        "key": "hemoglobin",
        "name_tokens": ("hemoglobina",),
        "aliases": (
            r"hemoglobina\s*\(\s*hb\s*\)",
            r"hemoglobina\s*\(\s*hgb\s*\)",
            r"hemoglobina\b",
            r"hemoglobin\b",
            r"\bhgb\b",
            r"\bhb\b",
        ),
        "exclude_terms": (
            "glicosilada",
            "glucosilada",
            "a1c",
            "hba1c",
            "corpuscular",
            "media",
            "chcm",
            "hcm",
            "mch",
            "mchc",
            "orina",
        ),
        "plausible_range": (2.0, 30.0),
    },
    {
        "key": "rbc",
        "name_tokens": ("globulos rojos", "eritrocitos"),
        "aliases": (
            r"recuento\s+de\s+globulos\s+rojos\b",
            r"recuento\s+de\s+eritrocitos\b",
            r"recuento\s+eritrocitario\b",
            r"globulos\s+rojos\b",
            r"eritrocitos\b",
            r"hematies\b",
            r"red\s+blood\s+cells?\b",
            r"\brbc\b",
        ),
        "exclude_terms": (
            "orina",
            "sedimento",
            "ancho",
            "rdw",
            "ade",
            "velocidad",
            "vsg",
        ),
        "plausible_range": (0.8, 12.0),
    },
    {
        "key": "wbc",
        "name_tokens": ("globulos blancos", "leucocitos"),
        "aliases": (
            r"recuento\s+de\s+globulos\s+blancos\b",
            r"recuento\s+de\s+leucocitos\b",
            r"recuento\s+leucocitario\b",
            r"globulos\s+blancos\b",
            r"leucocitos\b",
            r"white\s+blood\s+cells?\b",
            r"\bwbc\b",
            r"\bleuc\b",
        ),
        "exclude_terms": (
            "orina",
            "sedimento",
            "esterasa",
            "formula",
            "diferencial",
        ),
        "plausible_range": (0.3, 250.0),
    },
    {
        "key": "platelets",
        "name_tokens": ("plaquetas",),
        "aliases": (
            r"recuento\s+de\s+plaquetas\b",
            r"recuento\s+plaquetario\b",
            r"conteo\s+de\s+plaquetas\b",
            r"plaquetas\b",
            r"platelets?\b",
            r"\bplt\b",
            r"\bplaq\b",
        ),
        "exclude_terms": (
            "volumen",
            "vpm",
            "mpv",
            "distribucion",
            "pdw",
            "plaquetocrito",
            "pct",
        ),
        "plausible_range": (5.0, 2000.0),
    },
    {
        "key": "hematocrit",
        "name_tokens": ("hematocrito",),
        "aliases": (
            r"hematocrito\s*\(\s*hto?\s*\)",
            r"hematocrito\b",
            r"hematocrit\b",
            r"\bhct\b",
            r"\bhto\b",
        ),
        "exclude_terms": (),
        "plausible_range": (8.0, 85.0),
    },
    {
        "key": "fasting_glucose",
        "name_tokens": ("glucosa", "glicemia"),
        "aliases": (
            r"glucosa\s+en\s+ayunas\b",
            r"glicemia\s+en\s+ayunas\b",
            r"glucemia\s+en\s+ayunas\b",
            r"glicemia\s+basal\b",
            r"glucemia\s+basal\b",
            r"glucosa\s+basal\b",
            r"fasting\s+glucose\b",
            r"glucosa\s+serica\b",
            r"glucosa\b",
            r"glicemia\b",
            r"glucemia\b",
            r"glucose\b",
            r"\bglu\b",
        ),
        "exclude_terms": (
            "orina",
            "postprandial",
            "posprandial",
            "post carga",
            "postcarga",
            "curva",
            "tolerancia",
            "sullivan",
            "promedio",
            "estimada",
        ),
        "plausible_range": (20.0, 900.0),
    },
    {
        "key": "total_cholesterol",
        "name_tokens": ("colesterol total",),
        "aliases": (
            r"colesterol\s+total\b",
            r"total\s+cholesterol\b",
            r"colesterol\s+serico\b",
            r"colesterol\b",
            r"cholesterol\b",
        ),
        "exclude_terms": (
            "hdl",
            "ldl",
            "vldl",
            "no-hdl",
            "no hdl",
            "relacion",
            "indice",
            "ratio",
            "aterogen",
        ),
        "plausible_range": (40.0, 900.0),
    },
    {
        "key": "triglycerides",
        "name_tokens": ("trigliceridos",),
        "aliases": (
            r"trigliceridos\s+en\s+ayunas\b",
            r"trigliceridos\s+sericos\b",
            r"trigliceridos\b",
            r"triglycerides?\b",
            r"\btrig\b",
            r"\btg\b",
        ),
        "exclude_terms": ("relacion", "indice", "ratio"),
        "plausible_range": (15.0, 3000.0),
    },
    {
        "key": "serum_creatinine",
        "name_tokens": ("creatinina",),
        "aliases": (
            r"creatinina\s+serica\b",
            r"creatinina\s+en\s+suero\b",
            r"serum\s+creatinine\b",
            r"creatinina\b",
            r"creatinine\b",
            r"\bcrea\b",
        ),
        "exclude_terms": (
            "orina",
            "urinaria",
            "depuracion",
            "aclaramiento",
            "clearance",
            "albumina",
            "microalbumin",
            "proteina",
            "relacion",
            "ratio",
            "24 horas",
            "24h",
        ),
        "plausible_range": (0.1, 30.0),
    },
)

# Matches numbers including thousands separators (245.000 / 245,000 / 4.850.000) and decimals (13.5 / 13,5)
_VALUE_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9/])"
    r"(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)"
    r"(?:\s*(mg/d[l1]|mmol/l|umol/l|µmol/l|g/d[l1]|g/l|%|x\s*10\^?[36]\s*/\s*[uµ]?l|10\^?[36]\s*/\s*[uµ]?l|k/u?l|m/u?l|cel/mm3|/mm3|/mm³|/ul|/µl|mm3|u/l))?",
    re.IGNORECASE,
)


def _match_parameter_spec(param: LabParameter) -> dict[str, object] | None:
    folded_name = _fold_text(param.name)
    for spec in _PARAMETER_SPECS:
        tokens = spec["name_tokens"]  # type: ignore[assignment]
        if any(token in folded_name for token in tokens):  # type: ignore[operator]
            return spec
    return None


def _parse_numeric_token(raw_token: str, param_key: str, raw_unit: str | None) -> float | None:
    cleaned = raw_token.strip()
    if not cleaned:
        return None

    unit_folded = _fold_text(raw_unit or "").replace(" ", "")
    is_absolute_cell_unit = any(
        tok in unit_folded for tok in ("/mm3", "mm3", "/ul", "/µl", "cel/")
    ) and "10" not in unit_folded and "k/" not in unit_folded and "m/" not in unit_folded

    # Multiple separators like 4.850.000 or 4,850,000 -> definitely thousands grouping
    if cleaned.count(".") >= 2 or cleaned.count(",") >= 2:
        numeric_str = cleaned.replace(".", "").replace(",", "")
        try:
            return float(numeric_str)
        except ValueError:
            return None

    # Mixed separators like 1,234.5 or 1.234,5
    if "." in cleaned and "," in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            numeric_str = cleaned.replace(".", "").replace(",", ".")
        else:
            numeric_str = cleaned.replace(",", "")
        try:
            return float(numeric_str)
        except ValueError:
            return None

    # Single separator with exactly 3 trailing digits (e.g., 245.000 or 7,500 or 7.500)
    if re.fullmatch(r"\d{1,3}[.,]\d{3}", cleaned):
        if param_key in ("platelets", "wbc", "rbc"):
            left_part = int(re.split(r"[.,]", cleaned)[0])
            if param_key == "platelets" and left_part >= 20:
                return float(cleaned.replace(".", "").replace(",", ""))
            if is_absolute_cell_unit:
                return float(cleaned.replace(".", "").replace(",", ""))
            if param_key == "wbc" and left_part >= 1:
                # Both 7.500 (/mm3 -> /1000) and 7.500 (x10^3/uL) evaluate identically to 7.5!
                return float(cleaned.replace(",", "."))
        # For glucose/cholesterol/triglycerides/hemoglobin/creatinine, treat single separator as decimal
        return float(cleaned.replace(",", "."))

    # Standard decimal (point or Spanish comma)
    try:
        return float(cleaned.replace(",", "."))
    except ValueError:
        return None


def _normalize_value_and_unit(
    value: float,
    param_key: str,
    target_unit: str,
    raw_unit: str | None,
) -> tuple[float, bool, str | None]:
    """Normalize common Colombian/SI lab units into the catalog parameter's canonical unit."""

    unit_folded = _fold_text(raw_unit or "").replace(" ", "")

    if param_key == "hemoglobin":
        if "g/l" in unit_folded or (value > 35.0 and value <= 260.0 and "g/d" not in unit_folded):
            converted = round(value / 10.0, 2)
            return converted, True, f"Convertido automáticamente de {value:g} g/L a {converted:g} {target_unit}."
        return round(value, 2), False, None

    if param_key == "rbc":
        if value >= 100_000.0:
            converted = round(value / 1_000_000.0, 2)
            return (
                converted,
                True,
                f"Convertido automáticamente de {value:,.0f} /µL a {converted:g} {target_unit}.".replace(",", "."),
            )
        return round(value, 2), False, None

    if param_key == "wbc":
        if value >= 500.0:
            converted = round(value / 1_000.0, 2)
            return (
                converted,
                True,
                f"Convertido automáticamente de {value:,.0f} /mm³ a {converted:g} {target_unit}.".replace(",", "."),
            )
        return round(value, 2), False, None

    if param_key == "platelets":
        if value >= 10_000.0:
            converted = round(value / 1_000.0, 1)
            return (
                converted,
                True,
                f"Convertido automáticamente de {value:,.0f} /mm³ a {converted:g} {target_unit}.".replace(",", "."),
            )
        return round(value, 1), False, None

    if param_key == "hematocrit":
        if 0.08 <= value <= 0.85:
            converted = round(value * 100.0, 1)
            return converted, True, f"Convertido automáticamente de fracción {value:g} a {converted:g} %."
        return round(value, 1), False, None

    if param_key == "fasting_glucose":
        if "mmol" in unit_folded and value < 45.0:
            converted = round(value * 18.0182, 1)
            return converted, True, f"Convertido automáticamente de {value:g} mmol/L a {converted:g} mg/dL."
        return round(value, 1), False, None

    if param_key == "total_cholesterol":
        if "mmol" in unit_folded and value < 25.0:
            converted = round(value * 38.67, 1)
            return converted, True, f"Convertido automáticamente de {value:g} mmol/L a {converted:g} mg/dL."
        return round(value, 1), False, None

    if param_key == "triglycerides":
        if "mmol" in unit_folded and value < 35.0:
            converted = round(value * 88.57, 1)
            return converted, True, f"Convertido automáticamente de {value:g} mmol/L a {converted:g} mg/dL."
        return round(value, 1), False, None

    if param_key == "serum_creatinine":
        if ("umol" in unit_folded or "µmol" in unit_folded) or (value >= 25.0 and value <= 2500.0 and "mg" not in unit_folded):
            converted = round(value / 88.4, 2)
            return converted, True, f"Convertido automáticamente de {value:g} µmol/L a {converted:g} mg/dL."
        return round(value, 2), False, None

    return round(value, 2), False, None


def _extract_demographics(raw_text: str) -> tuple[int | None, str | None, str | None, bool]:
    folded = _fold_text(raw_text)

    # 1. Age extraction (strictly temporary, validated against 0-110 bounds)
    age_value: int | None = None
    age_unit: str | None = None

    age_patterns = (
        re.compile(r"(?:edad|age)\s*[:=\-]?\s*(\d{1,4})\s*(dias?|days?|mes(?:es)?|months?|anos?|years?|a\b)"),
        re.compile(r"(?:edad|age)\s*[:=\-]\s*(\d{1,3})\b"),
        re.compile(r"\b(\d{1,3})\s*(dias|meses|anos)\b"),
    )
    for pat in age_patterns:
        match = pat.search(folded)
        if not match:
            continue
        candidate_val = int(match.group(1))
        unit_raw = match.group(2) if match.lastindex and match.lastindex >= 2 else "anos"
        if unit_raw.startswith(("dia", "day")):
            candidate_unit = "days"
        elif unit_raw.startswith(("mes", "month")):
            candidate_unit = "months"
        else:
            candidate_unit = "years"
        try:
            resolve_age_profile(age_value=candidate_val, age_unit=candidate_unit)
            age_value = candidate_val
            age_unit = candidate_unit
            break
        except InvalidInputError:
            continue

    # 2. Biological sex extraction
    sex: str | None = None
    sex_label_match = re.search(
        r"(?:sexo|genero|sex|gender)\s*[:=\-]?\s*(femenin[oa]|masculin[oa]|mujer|hombre|female|male|\bf\b|\bm\b)",
        folded,
    )
    if sex_label_match:
        token = sex_label_match.group(1)
        if token.startswith(("f", "mujer")):
            sex = "female"
        elif token.startswith(("m", "hombre")):
            sex = "male"
    else:
        if re.search(r"\b(?:paciente\s+)?(?:femenin[oa]|mujer)\b", folded):
            sex = "female"
        elif re.search(r"\b(?:paciente\s+)?(?:masculin[oa]|hombre)\b", folded):
            sex = "male"

    # 3. Fasting indicator
    has_fasting = bool(re.search(r"\b(?:ayuno|ayunas|basal|fasting)\b", folded))

    return age_value, age_unit, sex, has_fasting


def _select_best_context(
    test: LabTest,
    age_profile: ResolvedAgeProfile | None,
    sex: str | None,
) -> str | None:
    if not test.contexts:
        return None

    contexts = list(test.contexts)

    def _pick_by_sex(candidates: list[str]) -> str | None:
        if not candidates:
            return None
        if sex == "female":
            for ctx in candidates:
                if "femenin" in _fold_text(ctx):
                    return ctx
        elif sex == "male":
            for ctx in candidates:
                if "masculin" in _fold_text(ctx):
                    return ctx
        return candidates[0]

    if age_profile is not None:
        grp = age_profile.population_group
        if grp == PopulationGroup.NEWBORN:
            for ctx in contexts:
                if "recien nacido" in _fold_text(ctx):
                    return ctx
        elif grp == PopulationGroup.CHILD:
            if age_profile.is_infant_under_1_year:
                for ctx in contexts:
                    if "lactante" in _fold_text(ctx):
                        return ctx
            for ctx in contexts:
                fc = _fold_text(ctx)
                if "nino" in fc and "lactante" not in fc:
                    return ctx
            for ctx in contexts:
                if "nino" in _fold_text(ctx):
                    return ctx
        elif grp == PopulationGroup.ADOLESCENT:
            picked = _pick_by_sex([c for c in contexts if "adolescente" in _fold_text(c)])
            if picked:
                return picked
        elif grp == PopulationGroup.OLDER_ADULT:
            picked = _pick_by_sex([c for c in contexts if "adulto mayor" in _fold_text(c)])
            if picked:
                return picked
        else:
            picked = _pick_by_sex(
                [c for c in contexts if "adulto" in _fold_text(c) and "mayor" not in _fold_text(c)]
            )
            if picked:
                return picked

    # No age detected -> choose adult context matching sex if available
    adult_candidates = [
        c for c in contexts if "adulto" in _fold_text(c) and "mayor" not in _fold_text(c)
    ]
    return _pick_by_sex(adult_candidates) or contexts[0]


def _extract_value_for_spec(
    lines: list[str],
    folded_lines: list[str],
    spec: dict[str, object],
    param: LabParameter,
) -> ExtractedLabParameter | None:
    aliases: tuple[str, ...] = spec["aliases"]  # type: ignore[assignment]
    exclude_terms: tuple[str, ...] = spec["exclude_terms"]  # type: ignore[assignment]
    min_ok, max_ok = spec["plausible_range"]  # type: ignore[misc]
    param_key = str(spec["key"])

    for alias_pattern in aliases:
        regex = re.compile(alias_pattern, re.IGNORECASE)
        for idx, fline in enumerate(folded_lines):
            match = regex.search(fline)
            if not match:
                continue
            if any(excl in fline for excl in exclude_terms):
                continue

            # Search right after the matched analyte name on the same line, or on the next line if split
            same_line_tail = fline[match.end() :]
            search_windows = [same_line_tail]
            if idx + 1 < len(folded_lines) and not _VALUE_TOKEN_RE.search(same_line_tail):
                next_line = folded_lines[idx + 1]
                if not any(excl in next_line for excl in exclude_terms):
                    search_windows.append(next_line)

            for window in search_windows:
                # Strip parenthetical reference hints like "(70 - 99)" if preceded by a value,
                # or skip leading range markers like "Ref:"
                for token_match in _VALUE_TOKEN_RE.finditer(window):
                    # Avoid picking a number inside an explicit reference range prefix like "ref 70-99"
                    prefix = window[: token_match.start()].strip()
                    if re.search(r"(?:ref|referencia|rango|normal|v\.?r\.?)\s*[:=\-]?\s*$", prefix):
                        continue

                    raw_num = token_match.group(1)
                    raw_unit = token_match.group(2)
                    parsed = _parse_numeric_token(raw_num, param_key, raw_unit)
                    if parsed is None or not math.isfinite(parsed) or parsed < 0:
                        continue

                    normalized, converted, conv_note = _normalize_value_and_unit(
                        value=parsed,
                        param_key=param_key,
                        target_unit=param.unit,
                        raw_unit=raw_unit,
                    )
                    if min_ok <= normalized <= max_ok:
                        return ExtractedLabParameter(
                            parameter_id=param.id,
                            parameter_name=param.name,
                            value=normalized,
                            unit=param.unit,
                            raw_value=raw_num,
                            raw_unit=raw_unit,
                            converted_unit=converted,
                            conversion_note=conv_note,
                        )
    return None


def parse_lab_document_text(
    raw_text: str,
    catalog_tests: list[LabTest],
    preferred_test_id: int | None = None,
    source_type: str = "text",
) -> LabDocumentExtractionResult:
    """Parse raw clinical report text and map extracted values to authorized catalog tests/parameters."""

    cleaned_text = raw_text.strip()
    if len(cleaned_text) < 6:
        raise InvalidInputError(
            "No se encontró texto clínico legible en el archivo cargado. Verifique que el documento "
            "sea un reporte de laboratorio nítido (PDF con texto, imagen clara o archivo TXT)."
        )

    lines = [line.strip() for line in cleaned_text.splitlines() if line.strip()]
    folded_lines = [_fold_text(line) for line in lines]

    age_value, age_unit, sex, has_fasting = _extract_demographics(cleaned_text)
    age_profile = (
        resolve_age_profile(age_value=age_value, age_unit=age_unit or "years")
        if age_value is not None
        else None
    )

    matches_by_test: list[tuple[LabTest, list[ExtractedLabParameter]]] = []
    for test in catalog_tests:
        extracted: list[ExtractedLabParameter] = []
        for param in test.parameters:
            spec = _match_parameter_spec(param)
            if spec is None:
                continue
            found = _extract_value_for_spec(lines, folded_lines, spec, param)
            if found is not None:
                extracted.append(found)
        matches_by_test.append((test, extracted))

    # Choose the test with the highest matched parameters (favoring preferred_test_id on ties)
    best_test: LabTest | None = None
    best_params: list[ExtractedLabParameter] = []
    for test, extracted in matches_by_test:
        if not extracted:
            continue
        if (
            best_test is None
            or len(extracted) > len(best_params)
            or (len(extracted) == len(best_params) and preferred_test_id == test.id)
        ):
            best_test = test
            best_params = extracted

    # If user explicitly picked a test and it has >=1 match while another only tied, keep user's test
    if preferred_test_id is not None and best_test is None:
        for test, extracted in matches_by_test:
            if test.id == preferred_test_id:
                best_test = test
                best_params = extracted
                break

    if best_test is None or not best_params:
        raise InvalidInputError(
            "No se identificaron parámetros compatibles con los exámenes admitidos por Sanova "
            "(Hemograma básico o Perfil metabólico, renal y lipídico). Verifique que el documento "
            "corresponda a uno de estos exámenes o ingrese los valores manualmente."
        )

    extracted_ids = {item.parameter_id for item in best_params}
    missing_required = tuple(
        param.name
        for param in best_test.parameters
        if param.required and param.id not in extracted_ids
    )
    detected_context = _select_best_context(best_test, age_profile, sex)

    warnings: list[str] = []
    if missing_required:
        warnings.append(
            f"Algunos parámetros obligatorios no aparecieron en el documento y deben completarse manualmente: {', '.join(missing_required)}."
        )
    if age_value is None:
        warnings.append(
            "No se detectó la edad del paciente en el documento; verifique o ingrese la edad temporal para ajustar el grupo poblacional."
        )
    if sex is None and any(
        "masculin" in _fold_text(ctx) or "femenin" in _fold_text(ctx) for ctx in best_test.contexts
    ):
        warnings.append(
            "No se detectó el sexo biológico en el reporte; verifique el contexto de referencia seleccionado antes de analizar."
        )
    if best_test.code == "metabolic_renal_lipid" and not has_fasting:
        warnings.append(
            "No se confirmó explícitamente condición de ayuno (≥ 8 h) en el reporte; verifique si la muestra fue tomada en ayunas."
        )

    return LabDocumentExtractionResult(
        detected_test_id=best_test.id,
        detected_test_name=best_test.name,
        detected_context=detected_context,
        detected_age_value=age_value,
        detected_age_unit=age_unit,
        detected_sex=sex,
        detected_fasting=has_fasting,
        extracted_parameters=tuple(best_params),
        missing_required_parameters=missing_required,
        warnings=tuple(warnings),
        source_type=source_type,
    )
