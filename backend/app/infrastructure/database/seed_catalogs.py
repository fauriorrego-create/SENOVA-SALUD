from dataclasses import dataclass
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.config.settings import Settings
from app.infrastructure.database.models import (
    LabParameterModel,
    LabTestModel,
    ModuleModel,
    ReferenceRangeModel,
    XrayFindingModel,
    XrayTypeModel,
)
from app.infrastructure.database.session import session_scope

REFERENCE_VERSION = "2026.2-multigrupo-nih-nhlbi-ada"
LEGACY_REFERENCE_VERSION = "2026.1-medlineplus-nih"


@dataclass(frozen=True)
class RangeSeed:
    min_value: float | None
    max_value: float
    context: str
    source: str
    methodology_note: str
    version: str = REFERENCE_VERSION


@dataclass(frozen=True)
class ParameterSeed:
    code: str
    name: str
    unit: str
    ranges: tuple[RangeSeed, ...]


@dataclass(frozen=True)
class LabTestSeed:
    code: str
    name: str
    description: str
    parameters: tuple[ParameterSeed, ...]


MEDLINEPLUS_HGB_SOURCE = "MedlinePlus Medical Encyclopedia (NIH/NLM) — https://medlineplus.gov/ency/article/003645.htm"
MEDLINEPLUS_RBC_SOURCE = "MedlinePlus Medical Encyclopedia (NIH/NLM) — https://medlineplus.gov/ency/article/003644.htm"
MEDLINEPLUS_WBC_SOURCE = "MedlinePlus Medical Encyclopedia (NIH/NLM) — https://medlineplus.gov/ency/article/003643.htm"
MEDLINEPLUS_PLT_SOURCE = "MedlinePlus Medical Encyclopedia (NIH/NLM) — https://medlineplus.gov/ency/article/003647.htm"
MEDLINEPLUS_HCT_SOURCE = "MedlinePlus Medical Encyclopedia (NIH/NLM) — https://medlineplus.gov/ency/article/003646.htm"
MEDLINEPLUS_CREAT_SOURCE = "MedlinePlus Medical Encyclopedia (NIH/NLM) — https://medlineplus.gov/ency/article/003475.htm"
MEDLINEPLUS_ADA_SOURCE = (
    "MedlinePlus (NIH/NLM) / ADA — https://medlineplus.gov/ency/article/003482.htm | "
    "https://diabetes.org/about-diabetes/diagnosis"
)
MEDLINEPLUS_NCEP_CHOL_SOURCE = (
    "MedlinePlus (NIH/NLM) / NCEP ATP III (NHLBI) — https://medlineplus.gov/lab-tests/cholesterol-levels/ | "
    "https://www.nhlbi.nih.gov/sites/default/files/media/docs/atglance.pdf"
)
MEDLINEPLUS_NCEP_TRIG_SOURCE = (
    "MedlinePlus (NIH/NLM) / NCEP ATP III (NHLBI) — https://medlineplus.gov/ency/article/003493.htm | "
    "https://www.nhlbi.nih.gov/sites/default/files/media/docs/atglance.pdf"
)
NHLBI_PEDIATRIC_LIPIDS_SOURCE = (
    "NHLBI Pediatric Cardiovascular Guidelines (NIH) — https://www.nhlbi.nih.gov/health-topics/integrated-guidelines-for-cardiovascular-health-and-risk-reduction-in-children-and-adolescents"
)
UIOWA_PEDIATRIC_CBC_SOURCE = (
    "MedlinePlus (NIH/NLM) / Pediatric Hematology Reference (UIHC) — https://medlineplus.gov/lab-tests/complete-blood-count-cbc/"
)
PEDIATRIC_CREAT_SOURCE = (
    "MedlinePlus (NIH/NLM) / Pediatric Renal Reference — https://medlineplus.gov/ency/article/003475.htm"
)

XRAY_TYPES_SEED = (
    (
        "chest_pa",
        "Radiografía de tórax PA (adultos y adultos mayores)",
        "Proyección posteroanterior de tórax en adultos (18–59 años) y adultos mayores (≥ 60 años). Compatible con TorchXRayVision DenseNet-121 para 4 hallazgos orientativos.",
    ),
    (
        "chest_ap",
        "Radiografía de tórax AP (adultos y adultos mayores)",
        "Proyección anteroposterior de tórax en adultos (18–59 años) y adultos mayores (≥ 60 años). Compatible con TorchXRayVision DenseNet-121 para 4 hallazgos orientativos.",
    ),
    (
        "chest_pediatric",
        "Radiografía de tórax pediátrica (niños y adolescentes)",
        "Estudio torácico para niños (29 días–11 años) y adolescentes (12–17 años). Visor clínico y validación activos; inferencia automatizada no disponible por ausencia de modelo pediátrico abierto validado.",
    ),
    (
        "chest_neonatal",
        "Radiografía de tórax neonatal (recién nacidos)",
        "Estudio torácico para recién nacidos (0–28 días). Visor clínico y validación activos; inferencia automatizada no disponible por ausencia de modelo neonatal abierto validado.",
    ),
)

XRAY_FINDINGS_SEED = (
    (
        "pneumonia",
        "Neumonía",
        "Hallazgo orientativo compatible con consolidación u opacidad pulmonar sugestiva de neumonía.",
    ),
    (
        "pneumothorax",
        "Neumotórax",
        "Hallazgo orientativo compatible con presencia de aire en el espacio pleural.",
    ),
    (
        "cardiomegaly",
        "Cardiomegalia",
        "Hallazgo orientativo compatible con aumento del índice cardiotorácico en proyección de tórax.",
    ),
    (
        "pleural_effusion",
        "Derrame pleural",
        "Hallazgo orientativo compatible con acumulación de líquido en el espacio pleural.",
    ),
)

LAB_TESTS_SEED: tuple[LabTestSeed, ...] = (
    LabTestSeed(
        code="basic_cbc",
        name="Hemograma básico (cobertura por grupo etario)",
        description=(
            "Evaluación orientativa de los cinco parámetros esenciales del hemograma con intervalos "
            "de referencia verificados para recién nacidos, niños, adolescentes, adultos y adultos mayores."
        ),
        parameters=(
            ParameterSeed(
                code="hemoglobin",
                name="Hemoglobina",
                unit="g/dL",
                ranges=(
                    RangeSeed(
                        14.5,
                        22.5,
                        "Recién nacido (0–28 días)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional neonatal a término (varía según día postnatal y edad gestacional)",
                    ),
                    RangeSeed(
                        9.5,
                        14.1,
                        "Niño — Lactante (1–11 meses)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional en lactantes (refleja descenso fisiológico de hemoglobina fetal)",
                    ),
                    RangeSeed(
                        11.5,
                        15.5,
                        "Niño (1–11 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional pediátrico (límites inclusivos [11.5, 15.5])",
                    ),
                    RangeSeed(
                        13.0,
                        16.0,
                        "Adolescente masculino (12–17 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente masculino (límites inclusivos [13.0, 16.0])",
                    ),
                    RangeSeed(
                        12.0,
                        16.0,
                        "Adolescente femenino (12–17 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente femenino (límites inclusivos [12.0, 16.0])",
                    ),
                    RangeSeed(
                        13.0,
                        18.0,
                        "Adulto masculino",
                        MEDLINEPLUS_HGB_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [13.0, 18.0]); varía según laboratorio, altitud y método analítico",
                    ),
                    RangeSeed(
                        12.0,
                        16.0,
                        "Adulto femenino",
                        MEDLINEPLUS_HGB_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [12.0, 16.0]); varía según laboratorio, altitud y embarazo",
                    ),
                    RangeSeed(
                        13.0,
                        18.0,
                        "Adulto mayor masculino (≥ 60 años)",
                        MEDLINEPLUS_HGB_SOURCE,
                        "Intervalo de referencia poblacional adulto (MedlinePlus NIH); interpretar en adultos mayores según reserva hematopoyética y comorbilidades",
                    ),
                    RangeSeed(
                        12.0,
                        16.0,
                        "Adulto mayor femenino (≥ 60 años)",
                        MEDLINEPLUS_HGB_SOURCE,
                        "Intervalo de referencia poblacional adulto (MedlinePlus NIH); interpretar en adultos mayores según reserva hematopoyética y comorbilidades",
                    ),
                ),
            ),
            ParameterSeed(
                code="rbc",
                name="Glóbulos rojos",
                unit="×10⁶/µL",
                ranges=(
                    RangeSeed(
                        4.0,
                        6.6,
                        "Recién nacido (0–28 días)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional neonatal a término (sangre total venosa)",
                    ),
                    RangeSeed(
                        3.1,
                        4.5,
                        "Niño — Lactante (1–11 meses)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional en lactantes (límites inclusivos [3.1, 4.5])",
                    ),
                    RangeSeed(
                        3.9,
                        5.3,
                        "Niño (1–11 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional pediátrico (límites inclusivos [3.9, 5.3])",
                    ),
                    RangeSeed(
                        4.5,
                        5.5,
                        "Adolescente masculino (12–17 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente masculino (límites inclusivos [4.5, 5.5])",
                    ),
                    RangeSeed(
                        4.1,
                        5.1,
                        "Adolescente femenino (12–17 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente femenino (límites inclusivos [4.1, 5.1])",
                    ),
                    RangeSeed(
                        4.6,
                        6.2,
                        "Adulto masculino",
                        MEDLINEPLUS_RBC_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [4.6, 6.2]); sangre total venosa, varía según laboratorio y altitud",
                    ),
                    RangeSeed(
                        4.2,
                        5.4,
                        "Adulto femenino",
                        MEDLINEPLUS_RBC_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [4.2, 5.4]); sangre total venosa, varía según laboratorio y altitud",
                    ),
                    RangeSeed(
                        4.6,
                        6.2,
                        "Adulto mayor masculino (≥ 60 años)",
                        MEDLINEPLUS_RBC_SOURCE,
                        "Intervalo de referencia poblacional adulto (MedlinePlus NIH); evaluar según altitud y estado clínico",
                    ),
                    RangeSeed(
                        4.2,
                        5.4,
                        "Adulto mayor femenino (≥ 60 años)",
                        MEDLINEPLUS_RBC_SOURCE,
                        "Intervalo de referencia poblacional adulto (MedlinePlus NIH); evaluar según altitud y estado clínico",
                    ),
                ),
            ),
            ParameterSeed(
                code="wbc",
                name="Glóbulos blancos",
                unit="×10³/µL",
                ranges=(
                    RangeSeed(
                        9.0,
                        30.0,
                        "Recién nacido (0–28 días)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional neonatal (leucocitosis fisiológica en primeros días de vida)",
                    ),
                    RangeSeed(
                        6.0,
                        17.5,
                        "Niño — Lactante (1–11 meses)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional en lactantes (6.000–17.500/µL)",
                    ),
                    RangeSeed(
                        5.0,
                        14.5,
                        "Niño (1–11 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional pediátrico (5.000–14.500/µL)",
                    ),
                    RangeSeed(
                        4.5,
                        11.0,
                        "Adolescente masculino (12–17 años)",
                        MEDLINEPLUS_WBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente (4.500–11.000/µL)",
                    ),
                    RangeSeed(
                        4.5,
                        11.0,
                        "Adolescente femenino (12–17 años)",
                        MEDLINEPLUS_WBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente (4.500–11.000/µL)",
                    ),
                    RangeSeed(
                        4.5,
                        11.0,
                        "Adulto masculino",
                        MEDLINEPLUS_WBC_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [4.5, 11.0], equivalente a 4.500–11.000/µL); varía según laboratorio",
                    ),
                    RangeSeed(
                        4.5,
                        11.0,
                        "Adulto femenino",
                        MEDLINEPLUS_WBC_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [4.5, 11.0], equivalente a 4.500–11.000/µL); varía según laboratorio",
                    ),
                    RangeSeed(
                        4.5,
                        11.0,
                        "Adulto mayor masculino (≥ 60 años)",
                        MEDLINEPLUS_WBC_SOURCE,
                        "Intervalo de referencia poblacional adulto (4.500–11.000/µL)",
                    ),
                    RangeSeed(
                        4.5,
                        11.0,
                        "Adulto mayor femenino (≥ 60 años)",
                        MEDLINEPLUS_WBC_SOURCE,
                        "Intervalo de referencia poblacional adulto (4.500–11.000/µL)",
                    ),
                ),
            ),
            ParameterSeed(
                code="platelets",
                name="Plaquetas",
                unit="×10³/µL",
                ranges=(
                    RangeSeed(
                        150.0,
                        450.0,
                        "Recién nacido (0–28 días)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional neonatal (150.000–450.000/µL; varía según edad gestacional)",
                    ),
                    RangeSeed(
                        150.0,
                        450.0,
                        "Niño — Lactante (1–11 meses)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional en lactantes (150.000–450.000/µL)",
                    ),
                    RangeSeed(
                        150.0,
                        450.0,
                        "Niño (1–11 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional pediátrico (150.000–450.000/µL)",
                    ),
                    RangeSeed(
                        150.0,
                        450.0,
                        "Adolescente masculino (12–17 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente (150.000–450.000/µL)",
                    ),
                    RangeSeed(
                        150.0,
                        450.0,
                        "Adolescente femenino (12–17 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente (150.000–450.000/µL)",
                    ),
                    RangeSeed(
                        150.0,
                        400.0,
                        "Adulto masculino",
                        MEDLINEPLUS_PLT_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [150, 400], equivalente a 150.000–400.000/µL); varía según contador hematológico",
                    ),
                    RangeSeed(
                        150.0,
                        400.0,
                        "Adulto femenino",
                        MEDLINEPLUS_PLT_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [150, 400], equivalente a 150.000–400.000/µL); varía según contador hematológico",
                    ),
                    RangeSeed(
                        150.0,
                        400.0,
                        "Adulto mayor masculino (≥ 60 años)",
                        MEDLINEPLUS_PLT_SOURCE,
                        "Intervalo de referencia poblacional adulto (150.000–400.000/µL)",
                    ),
                    RangeSeed(
                        150.0,
                        400.0,
                        "Adulto mayor femenino (≥ 60 años)",
                        MEDLINEPLUS_PLT_SOURCE,
                        "Intervalo de referencia poblacional adulto (150.000–400.000/µL)",
                    ),
                ),
            ),
            ParameterSeed(
                code="hematocrit",
                name="Hematocrito",
                unit="%",
                ranges=(
                    RangeSeed(
                        45.0,
                        67.0,
                        "Recién nacido (0–28 días)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional neonatal a término (45–67 %)",
                    ),
                    RangeSeed(
                        28.0,
                        42.0,
                        "Niño — Lactante (1–11 meses)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional en lactantes (28–42 %)",
                    ),
                    RangeSeed(
                        34.0,
                        45.0,
                        "Niño (1–11 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional pediátrico (34–45 %)",
                    ),
                    RangeSeed(
                        36.0,
                        51.0,
                        "Adolescente masculino (12–17 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente masculino (36–51 %)",
                    ),
                    RangeSeed(
                        33.0,
                        51.0,
                        "Adolescente femenino (12–17 años)",
                        UIOWA_PEDIATRIC_CBC_SOURCE,
                        "Intervalo de referencia poblacional adolescente femenino (33–51 %)",
                    ),
                    RangeSeed(
                        40.0,
                        55.0,
                        "Adulto masculino",
                        MEDLINEPLUS_HCT_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [40.0, 55.0]); varía según altitud, hidratación y laboratorio",
                    ),
                    RangeSeed(
                        36.0,
                        48.0,
                        "Adulto femenino",
                        MEDLINEPLUS_HCT_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [36.0, 48.0]); varía según altitud, embarazo y laboratorio",
                    ),
                    RangeSeed(
                        40.0,
                        55.0,
                        "Adulto mayor masculino (≥ 60 años)",
                        MEDLINEPLUS_HCT_SOURCE,
                        "Intervalo de referencia poblacional adulto (40–55 %); varía según hidratación y altitud",
                    ),
                    RangeSeed(
                        36.0,
                        48.0,
                        "Adulto mayor femenino (≥ 60 años)",
                        MEDLINEPLUS_HCT_SOURCE,
                        "Intervalo de referencia poblacional adulto (36–48 %); varía según hidratación y altitud",
                    ),
                ),
            ),
        ),
    ),
    LabTestSeed(
        code="metabolic_renal_lipid",
        name="Perfil metabólico, renal y lipídico (cobertura por grupo etario)",
        description=(
            "Evaluación orientativa de glucosa en ayunas, perfil lipídico básico y creatinina sérica "
            "según guías ADA, NCEP ATP III, NHLBI pediátrico y MedlinePlus NIH. En recién nacidos solo "
            "cuenta con referencia verificada la creatinina sérica."
        ),
        parameters=(
            ParameterSeed(
                code="fasting_glucose",
                name="Glucosa en ayunas",
                unit="mg/dL",
                ranges=(
                    # Recién nacido intentionally omitted: neonates do not undergo 8 h fasting screening
                    RangeSeed(
                        70.0,
                        99.0,
                        "Niño (2–11 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_ADA_SOURCE,
                        "Límite de decisión clínica ADA pediátrico (< 100 mg/dL normal; 100–125 alterada; ≥ 126 criterio a confirmar)",
                    ),
                    RangeSeed(
                        70.0,
                        99.0,
                        "Adolescente masculino (12–17 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_ADA_SOURCE,
                        "Límite de decisión clínica ADA (< 100 mg/dL normal; 100–125 alterada; ≥ 126 criterio a confirmar)",
                    ),
                    RangeSeed(
                        70.0,
                        99.0,
                        "Adolescente femenino (12–17 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_ADA_SOURCE,
                        "Límite de decisión clínica ADA (< 100 mg/dL normal; 100–125 alterada; ≥ 126 criterio a confirmar)",
                    ),
                    RangeSeed(
                        70.0,
                        99.0,
                        "Adulto masculino (ayuno ≥ 8 h)",
                        MEDLINEPLUS_ADA_SOURCE,
                        "Límite de decisión clínica ADA (ayuno ≥ 8 h, inclusivo [70, 99]); 100–125 mg/dL glucemia alterada en ayunas; ≥ 126 mg/dL criterio orientativo a confirmar",
                    ),
                    RangeSeed(
                        70.0,
                        99.0,
                        "Adulto femenino (ayuno ≥ 8 h)",
                        MEDLINEPLUS_ADA_SOURCE,
                        "Límite de decisión clínica ADA (ayuno ≥ 8 h, inclusivo [70, 99]); 100–125 mg/dL glucemia alterada en ayunas; ≥ 126 mg/dL criterio orientativo a confirmar",
                    ),
                    RangeSeed(
                        70.0,
                        99.0,
                        "Adulto mayor masculino (≥ 60 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_ADA_SOURCE,
                        "Límite de decisión clínica ADA (ayuno ≥ 8 h, inclusivo [70, 99]); individualizar metas en adultos mayores según valoración médica",
                    ),
                    RangeSeed(
                        70.0,
                        99.0,
                        "Adulto mayor femenino (≥ 60 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_ADA_SOURCE,
                        "Límite de decisión clínica ADA (ayuno ≥ 8 h, inclusivo [70, 99]); individualizar metas en adultos mayores según valoración médica",
                    ),
                ),
            ),
            ParameterSeed(
                code="total_cholesterol",
                name="Colesterol total",
                unit="mg/dL",
                ranges=(
                    # Recién nacido intentionally omitted: NHLBI pediatric lipid cutoffs start at >= 2 years
                    RangeSeed(
                        None,
                        170.0,
                        "Niño (2–11 años, ayuno ≥ 8 h)",
                        NHLBI_PEDIATRIC_LIPIDS_SOURCE,
                        "Límite de decisión clínica NHLBI pediátrico (< 170 mg/dL aceptable; 170–199 límite alto; ≥ 200 alto)",
                    ),
                    RangeSeed(
                        None,
                        170.0,
                        "Adolescente masculino (12–17 años, ayuno ≥ 8 h)",
                        NHLBI_PEDIATRIC_LIPIDS_SOURCE,
                        "Límite de decisión clínica NHLBI pediátrico (< 170 mg/dL aceptable; 170–199 límite alto; ≥ 200 alto)",
                    ),
                    RangeSeed(
                        None,
                        170.0,
                        "Adolescente femenino (12–17 años, ayuno ≥ 8 h)",
                        NHLBI_PEDIATRIC_LIPIDS_SOURCE,
                        "Límite de decisión clínica NHLBI pediátrico (< 170 mg/dL aceptable; 170–199 límite alto; ≥ 200 alto)",
                    ),
                    RangeSeed(
                        None,
                        200.0,
                        "Adulto masculino (ayuno ≥ 8 h)",
                        MEDLINEPLUS_NCEP_CHOL_SOURCE,
                        "Límite de decisión clínica NCEP ATP III (límite superior exclusivo < 200 mg/dL); 200–239 límite alto; ≥ 240 alto",
                    ),
                    RangeSeed(
                        None,
                        200.0,
                        "Adulto femenino (ayuno ≥ 8 h)",
                        MEDLINEPLUS_NCEP_CHOL_SOURCE,
                        "Límite de decisión clínica NCEP ATP III (límite superior exclusivo < 200 mg/dL); 200–239 límite alto; ≥ 240 alto",
                    ),
                    RangeSeed(
                        None,
                        200.0,
                        "Adulto mayor masculino (≥ 60 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_NCEP_CHOL_SOURCE,
                        "Límite de decisión clínica NCEP ATP III (< 200 mg/dL); considerar tratamiento hipolipemiante y perfil cardiovascular global",
                    ),
                    RangeSeed(
                        None,
                        200.0,
                        "Adulto mayor femenino (≥ 60 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_NCEP_CHOL_SOURCE,
                        "Límite de decisión clínica NCEP ATP III (< 200 mg/dL); considerar tratamiento hipolipemiante y perfil cardiovascular global",
                    ),
                ),
            ),
            ParameterSeed(
                code="triglycerides",
                name="Triglicéridos",
                unit="mg/dL",
                ranges=(
                    # Recién nacido intentionally omitted: no fasting lipid screening cutoff for neonates
                    RangeSeed(
                        None,
                        75.0,
                        "Niño (2–11 años, ayuno ≥ 8 h)",
                        NHLBI_PEDIATRIC_LIPIDS_SOURCE,
                        "Límite de decisión clínica NHLBI pediátrico (< 75 mg/dL en 2–9 años; para 10–11 años la guía usa < 90 mg/dL)",
                    ),
                    RangeSeed(
                        None,
                        90.0,
                        "Adolescente masculino (12–17 años, ayuno ≥ 8 h)",
                        NHLBI_PEDIATRIC_LIPIDS_SOURCE,
                        "Límite de decisión clínica NHLBI pediátrico 10–19 años (< 90 mg/dL aceptable; 90–129 límite alto; ≥ 130 alto)",
                    ),
                    RangeSeed(
                        None,
                        90.0,
                        "Adolescente femenino (12–17 años, ayuno ≥ 8 h)",
                        NHLBI_PEDIATRIC_LIPIDS_SOURCE,
                        "Límite de decisión clínica NHLBI pediátrico 10–19 años (< 90 mg/dL aceptable; 90–129 límite alto; ≥ 130 alto)",
                    ),
                    RangeSeed(
                        None,
                        150.0,
                        "Adulto masculino (ayuno ≥ 8 h)",
                        MEDLINEPLUS_NCEP_TRIG_SOURCE,
                        "Límite de decisión clínica NCEP ATP III (ayuno 9–12 h recomendado, límite superior exclusivo < 150 mg/dL); 150–199 límite alto; ≥ 200 alto",
                    ),
                    RangeSeed(
                        None,
                        150.0,
                        "Adulto femenino (ayuno ≥ 8 h)",
                        MEDLINEPLUS_NCEP_TRIG_SOURCE,
                        "Límite de decisión clínica NCEP ATP III (ayuno 9–12 h recomendado, límite superior exclusivo < 150 mg/dL); 150–199 límite alto; ≥ 200 alto",
                    ),
                    RangeSeed(
                        None,
                        150.0,
                        "Adulto mayor masculino (≥ 60 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_NCEP_TRIG_SOURCE,
                        "Límite de decisión clínica NCEP ATP III (< 150 mg/dL); interpretar junto con riesgo cardiometabólico",
                    ),
                    RangeSeed(
                        None,
                        150.0,
                        "Adulto mayor femenino (≥ 60 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_NCEP_TRIG_SOURCE,
                        "Límite de decisión clínica NCEP ATP III (< 150 mg/dL); interpretar junto con riesgo cardiometabólico",
                    ),
                ),
            ),
            ParameterSeed(
                code="serum_creatinine",
                name="Creatinina sérica",
                unit="mg/dL",
                ranges=(
                    RangeSeed(
                        0.3,
                        1.0,
                        "Recién nacido (0–28 días)",
                        PEDIATRIC_CREAT_SOURCE,
                        "Intervalo de referencia poblacional neonatal a término (refleja inicialmente creatinina materna y desciende en la primera semana)",
                    ),
                    RangeSeed(
                        0.3,
                        0.7,
                        "Niño (2–11 años, ayuno ≥ 8 h)",
                        PEDIATRIC_CREAT_SOURCE,
                        "Intervalo de referencia poblacional pediátrico (aumenta progresivamente con la masa muscular)",
                    ),
                    RangeSeed(
                        0.6,
                        1.1,
                        "Adolescente masculino (12–17 años, ayuno ≥ 8 h)",
                        PEDIATRIC_CREAT_SOURCE,
                        "Intervalo de referencia poblacional adolescente masculino (límites inclusivos [0.6, 1.1])",
                    ),
                    RangeSeed(
                        0.5,
                        0.9,
                        "Adolescente femenino (12–17 años, ayuno ≥ 8 h)",
                        PEDIATRIC_CREAT_SOURCE,
                        "Intervalo de referencia poblacional adolescente femenino (límites inclusivos [0.5, 0.9])",
                    ),
                    RangeSeed(
                        0.7,
                        1.3,
                        "Adulto masculino (ayuno ≥ 8 h)",
                        MEDLINEPLUS_CREAT_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [0.7, 1.3]); varía según masa muscular, edad y método analítico (enzimático/Jaffé)",
                    ),
                    RangeSeed(
                        0.6,
                        1.1,
                        "Adulto femenino (ayuno ≥ 8 h)",
                        MEDLINEPLUS_CREAT_SOURCE,
                        "Intervalo de referencia poblacional (límites inclusivos [0.6, 1.1]); varía según masa muscular, edad y método analítico (enzimático/Jaffé)",
                    ),
                    RangeSeed(
                        0.7,
                        1.3,
                        "Adulto mayor masculino (≥ 60 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_CREAT_SOURCE,
                        "Intervalo de referencia poblacional adulto (MedlinePlus NIH); en adultos mayores la menor masa muscular puede enmascarar menor TFGe",
                    ),
                    RangeSeed(
                        0.6,
                        1.1,
                        "Adulto mayor femenino (≥ 60 años, ayuno ≥ 8 h)",
                        MEDLINEPLUS_CREAT_SOURCE,
                        "Intervalo de referencia poblacional adulto (MedlinePlus NIH); en adultos mayores la menor masa muscular puede enmascarar menor TFGe",
                    ),
                ),
            ),
        ),
    ),
)


def _upsert_module(session: Session, code: str, name: str, description: str) -> ModuleModel:
    existing = session.scalars(select(ModuleModel).where(ModuleModel.code == code)).first()
    if existing:
        existing.name = name
        existing.description = description
        existing.status = "active"
        return existing
    record = ModuleModel(code=code, name=name, description=description, status="active")
    session.add(record)
    session.flush()
    return record


def seed_approved_catalogs(session: Session) -> dict[str, int]:
    """Idempotently populate approved modules, multi-population X-ray catalogs, and verified lab ranges."""

    mod_xray = _upsert_module(
        session,
        code="xray-analysis",
        name="Análisis de radiografías (rayos X)",
        description="Módulo de apoyo orientativo para radiografías de tórax por grupo poblacional mediante visión artificial y Deep Learning.",
    )
    mod_lab = _upsert_module(
        session,
        code="lab-analysis",
        name="Análisis de resultados de laboratorio",
        description="Módulo de interpretación orientativa de parámetros de laboratorio por grupo etario mediante reglas verificadas y ML controlado.",
    )

    xray_type_count = 0
    xray_finding_count = 0
    for code, name, description in XRAY_TYPES_SEED:
        xtype = session.scalars(select(XrayTypeModel).where(XrayTypeModel.code == code)).first()
        if xtype is None:
            xtype = XrayTypeModel(
                module_id=mod_xray.id,
                code=code,
                name=name,
                description=description,
                status="active",
            )
            session.add(xtype)
            session.flush()
        else:
            xtype.name = name
            xtype.description = description
            xtype.status = "active"
        xray_type_count += 1

        # Only adult PA/AP chest X-ray types map directly to the 4 approved findings of DenseNet-121
        if code in ("chest_pa", "chest_ap"):
            for f_code, f_name, f_desc in XRAY_FINDINGS_SEED:
                finding = session.scalars(
                    select(XrayFindingModel).where(
                        XrayFindingModel.xray_type_id == xtype.id,
                        XrayFindingModel.code == f_code,
                    )
                ).first()
                if finding is None:
                    finding = XrayFindingModel(
                        xray_type_id=xtype.id,
                        code=f_code,
                        name=f_name,
                        description=f_desc,
                        status="active",
                    )
                    session.add(finding)
                else:
                    finding.name = f_name
                    finding.description = f_desc
                    finding.status = "active"
                xray_finding_count += 1

    lab_test_count = 0
    lab_param_count = 0
    ref_range_count = 0

    for test_seed in LAB_TESTS_SEED:
        lab_test = session.scalars(
            select(LabTestModel).where(LabTestModel.code == test_seed.code)
        ).first()
        if lab_test is None:
            lab_test = LabTestModel(
                module_id=mod_lab.id,
                code=test_seed.code,
                name=test_seed.name,
                description=test_seed.description,
                status="active",
            )
            session.add(lab_test)
            session.flush()
        else:
            lab_test.name = test_seed.name
            lab_test.description = test_seed.description
            lab_test.status = "active"
        lab_test_count += 1

        for param_seed in test_seed.parameters:
            param = session.scalars(
                select(LabParameterModel).where(
                    LabParameterModel.lab_test_id == lab_test.id,
                    LabParameterModel.code == param_seed.code,
                )
            ).first()
            if param is None:
                param = LabParameterModel(
                    lab_test_id=lab_test.id,
                    code=param_seed.code,
                    name=param_seed.name,
                    unit=param_seed.unit,
                    required=True,
                    allow_negative=False,
                    status="active",
                )
                session.add(param)
                session.flush()
            else:
                param.name = param_seed.name
                param.unit = param_seed.unit
                param.status = "active"
            lab_param_count += 1

            # Deprecate superseded version rows so only the current versioned catalog stays active
            legacy_rows = session.scalars(
                select(ReferenceRangeModel).where(
                    ReferenceRangeModel.parameter_id == param.id,
                    ReferenceRangeModel.version != REFERENCE_VERSION,
                    ReferenceRangeModel.status == "active",
                )
            ).all()
            for legacy in legacy_rows:
                legacy.status = "deprecated"

            for range_seed in param_seed.ranges:
                ref = session.scalars(
                    select(ReferenceRangeModel).where(
                        ReferenceRangeModel.parameter_id == param.id,
                        ReferenceRangeModel.context == range_seed.context,
                        ReferenceRangeModel.version == range_seed.version,
                    )
                ).first()
                if ref is None:
                    ref = ReferenceRangeModel(
                        parameter_id=param.id,
                        min_value=range_seed.min_value,
                        max_value=range_seed.max_value,
                        context=range_seed.context,
                        source=range_seed.source,
                        methodology_note=range_seed.methodology_note,
                        version=range_seed.version,
                        status="active",
                    )
                    session.add(ref)
                else:
                    ref.min_value = range_seed.min_value
                    ref.max_value = range_seed.max_value
                    ref.source = range_seed.source
                    ref.methodology_note = range_seed.methodology_note
                    ref.status = "active"
                ref_range_count += 1

    session.commit()
    return {
        "modules": 2,
        "xray_types": xray_type_count,
        "xray_findings": xray_finding_count,
        "lab_tests": lab_test_count,
        "lab_parameters": lab_param_count,
        "reference_ranges": ref_range_count,
    }


def main() -> int:
    settings = Settings()
    with session_scope(settings) as session:
        summary = seed_approved_catalogs(session)
    print("CATALOG_SEED_OK:", summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
