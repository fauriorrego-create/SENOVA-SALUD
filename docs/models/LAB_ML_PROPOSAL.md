# Propuesta Técnica de Machine Learning para Laboratorio — CDC NHANES (T09, T11, T16)

**Estado:** **Diagnóstico avanzado completado (26/11/2026) — Recomendación técnica: NO activar como clasificador binario productivo; mantener deshabilitado hasta decisión del comité académico.**
**Regla fundamental:** El motor de reglas deterministas (`deterministic-rules-v1`) permanece completamente independiente y **nunca** se presenta como Machine Learning.
**Nota verificada de diccionario 2021–2023:** en el archivo oficial `TRIGLY_L.xpt` del ciclo `2021–2023`, la variable de triglicéridos en `mg/dL` es **`LBXTLG`** (reemplazando `LBXTR` de ciclos previos por cambio de método analítico). El manifiesto completo está en `docs/models/lab_model_v1.0.0_manifest.json` y el diagnóstico estadístico avanzado (IC 95 %, Youden J, 5×5 CV, calibración por edad, coeficientes/OR y confusión por estatinas) en `docs/models/lab_model_v1.0.0_diagnostics.json`.

---

## 1. Procedencia, licencia y ciclos disponibles de CDC NHANES

- **Fuente oficial:** Centers for Disease Control and Prevention (CDC) / National Center for Health Statistics (NCHS) — *National Health and Nutrition Examination Survey (NHANES)* (`https://wwwn.cdc.gov/nchs/nhanes/search/default.aspx`).
- **Licencia:** **Dominio público** (obra del gobierno federal de EE. UU., sin datos personales identificables; clave anónima `SEQN`).
- **Ciclos recomendados para evaluación:**
  1. **Ciclo principal recomendado: `August 2021 – August 2023` (archivos `*_L.xpt`)** — cohorte pública más reciente con archivos completos publicados para `DEMO_L`, `CBC_L`, `GLU_L`, `GHB_L`, `TCHOL_L`, `TRIGLY_L`, `BIOPRO_L` y `FASTQX_L`.
  2. **Ciclo complementario/validación temporal: `2017 – March 2020 Pre-Pandemic` (archivos `P_*.xpt`)** — permite probar estabilidad temporal (ojo: en 2021–2023 cambió el método de laboratorio de triglicéridos respecto a ciclos previos; no mezclar sin verificar calibración analítica según las guías NCHS).

---

## 2. Diccionario de variables y compatibilidad de unidades con Sanova

| Parámetro en Sanova | Prueba en Sanova | Archivo NHANES (`2021–2023`) | Variable NHANES | Unidad NHANES | Unidad Sanova | Compatibilidad |
|---|---|---|---|---|---|---|
| Hemoglobina | Hemograma básico | `CBC_L` | `LBXHGB` | `g/dL` | `g/dL` | Exacta (1:1) |
| Glóbulos rojos | Hemograma básico | `CBC_L` | `LBXRBCSI` | `×10⁶ células/µL` | `×10⁶/µL` | Exacta (1:1) |
| Glóbulos blancos | Hemograma básico | `CBC_L` | `LBXWBCSI` | `×10³ células/µL` | `×10³/µL` | Exacta (1:1) |
| Plaquetas | Hemograma básico | `CBC_L` | `LBXPLTSI` | `×10³ células/µL` | `×10³/µL` | Exacta (1:1) |
| Hematocrito | Hemograma básico | `CBC_L` | `LBXHCT` | `%` | `%` | Exacta (1:1) |
| Glucosa en ayunas | Perfil metabólico, renal y lipídico | `GLU_L` | `LBXGLU` | `mg/dL` | `mg/dL` | Exacta (1:1) |
| Colesterol total | Perfil metabólico, renal y lipídico | `TCHOL_L` | `LBXTC` | `mg/dL` | `mg/dL` | Exacta (1:1) |
| Triglicéridos | Perfil metabólico, renal y lipídico | `TRIGLY_L` (ayuno) / `BIOPRO_L` (`LBXSTR`) | `LBXTR` | `mg/dL` | `mg/dL` | Exacta (1:1, preferir `TRIGLY_L` en submuestra en ayunas) |
| Creatinina sérica | Perfil metabólico, renal y lipídico | `BIOPRO_L` | `LBXSCR` | `mg/dL` | `mg/dL` | Exacta (1:1) |
| **Etiqueta externa (NO entrada)** | *No solicitada en formulario* | `GHB_L` | `LBXGH` | `%` (HbA1c) | N/A | Etiqueta objetivo `LBXGH >= 5.7` |
| Sexo biológico | Implícito en `context` | `DEMO_L` | `RIAGENDR` | `1=Masc, 2=Fem` | `Adulto masculino/femenino` | Exacta |
| Edad (adultos ≥ 18) | **NO existe aún en el formulario actual** | `DEMO_L` | `RIDAGEYR` | años (tope 80) | *Pendiente definir* | Requiere decisión del equipo |
| Horas de ayuno | Implícito en `context` (`ayuno ≥ 8 h`) | `FASTQX_L` | `PHAFSTHR` | horas | `≥ 8 h` | Filtro de cohorte (`PHAFSTHR >= 8`) |

---

## 3. Verificación metodológica (ayuno, faltantes, pesos, desbalance y fuga)

1. **Contexto de ayuno:** `GLU_L` y `TRIGLY_L` se miden únicamente en la submuestra matutina en ayunas (`FASTQX_L`: filtrar `PHAFSTHR >= 8` y `RIDAGEYR >= 18`, excluyendo embarazo si se usa `RIDEXPRG == 1`).
2. **Valores faltantes:** debido a que `GLU_L` y `TRIGLY_L` cubren una submuestra (~50 % de examinados MEC), primero se filtra la cohorte elegible con `LBXGH` no nulo y ayuno `≥ 8 h`; los faltantes residuales en predictores se imputan **exclusivamente dentro del `Pipeline` ajustado con datos de entrenamiento** (`SimpleImputer(strategy='median')`).
3. **Representatividad poblacional y pesos muestrales:** NHANES representa población civil no institucionalizada de EE. UU. (sesgo geográfico/étnico frente a Colombia que deberá documentarse como limitación). El ciclo `2021–2023` incorpora pesos específicos de flebotomía (`WTPH2YR`) y submuestra de ayuno (`WTSAF2YR`; en `2017–2020`, `WTSAFPRP`). Se evaluará entrenamiento ponderado vs no ponderado y métricas ponderadas/no ponderadas.
4. **Desbalance de clases:** con el umbral orientativo ADA `HbA1c >= 5.7 %` (prediabetes + diabetes en adultos), la prevalencia esperada en adultos NHANES se ubica típicamente entre `30 %` y `40 %` (desbalance moderado); para `HbA1c >= 6.5 %` el desbalance es severo (`~10–14 %`). Se propone iniciar con **`LBXGH >= 5.7 %`** usando `class_weight='balanced'`, validación cruzada estratificada (`StratifiedKFold`) y calibración de probabilidades (`CalibratedClassifierCV`).
5. **Riesgo crítico de fuga de información (análisis sobre `Glucosa en ayunas`):**
   - `LBXGH` (HbA1c) y diagnósticos previos (`DIQ010`) están **estrictamente prohibidos** como predictores (`FORBIDDEN_TARGET_LEAKAGE_COLUMNS` en `lab_ml_pipeline.py`).
   - **Advertencia sobre `Glucosa en ayunas (LBXGLU)`:** aunque `LBXGLU` es una medición distinta de `LBXGH`, clínicamente la ADA utiliza glucosa en ayunas (`≥ 100 mg/dL`) como **criterio co-diagnóstico** de alteración glucémica. Incluir `LBXGLU` incrementa el AUROC pero puede hacer que el modelo reproduzca principalmente el umbral glucémico ya cubierto por las reglas deterministas; **excluir `LBXGLU`** evita esa redundancia pero deja solo `3` biomarcadores (`Colesterol total`, `Triglicéridos`, `Creatinina sérica`) + `Sexo` en el formulario actual del perfil metabólico.

---

## 4. Auditoría de disponibilidad real en el formulario de Sanova (requiere decisión)

Al inspeccionar el formulario real actual (`LabDynamicForm.tsx` y `seed_catalogs.py`), se identificó una brecha importante que **debe definirse antes de entrenar**:

- Actualmente Sanova separa las pruebas en **dos formularios independientes**:
  1. `Hemograma básico (adultos)`: 5 parámetros + sexo (`context`).
  2. `Perfil metabólico, renal y lipídico (adultos)`: 4 parámetros (`Glucosa en ayunas`, `Colesterol total`, `Triglicéridos`, `Creatinina sérica`) + sexo/ayuno (`context`).
- Ninguno de los dos formularios solicita actualmente **edad (`RIDAGEYR`)**, una de las covariables más informativas en NHANES para alteración glucémica.

### Opciones propuestas para aprobación antes de entrenar (`T09`/`T16`)

| Opción | Variables predictoras exactas (100 % presentes en formulario) | Cambios requeridos en formulario/BD | Ventajas y riesgos |
|---|---|---|---|
| **Opción A (Recomendada, sin alterar pruebas existentes)** | `total_cholesterol`, `triglycerides`, `serum_creatinine` + `sex` (del `context` del Perfil metabólico, **excluyendo `fasting_glucose`** para cero solapamiento co-diagnóstico con HbA1c). | Ninguno en BD ni formulario; el ML se activa solo al analizar el *Perfil metabólico, renal y lipídico* y se presenta separado de las reglas deterministas. | Cero fuga co-diagnóstica y 100 % compatible hoy; discriminación moderada porque no usa edad ni hemograma. |
| **Opción B (Agregando edad opcional en años adultos)** | Igual que Opción A + `age_years` (`18–110`, campo temporal no persistido en BD). | Agregar campo temporal `Edad (años)` en `LabDynamicForm` y `LabAnalyzeRequest` (sin almacenar). | Mejora sustancial de capacidad discriminativa y calibración sin introducir fuga glucémica. |
| **Opción C (Incluyendo `fasting_glucose` explícitamente)** | `fasting_glucose`, `total_cholesterol`, `triglycerides`, `serum_creatinine` + `sex` (+ opcional `age_years`). | Ninguno (o solo edad temporal). | Mayor AUROC, pero dominado por `fasting_glucose`; requiere advertir que complementa (no independiza) el criterio glucémico de reglas. |

---

## 5. Metodología reproducible preparada (`machine_learning/training/lab_ml_pipeline.py`)

Una vez aprobada la opción (A, B o C), el pipeline ya implementado y probado ejecutará:
1. División estratificada entrenamiento/prueba (`80 % / 20 %`, semilla `42`).
2. Preprocesamiento ajustado exclusivamente en entrenamiento (`SimpleImputer` + `StandardScaler` para regresión logística + `OneHotEncoder` para sexo).
3. Comparación en `StratifiedKFold(n_splits=5)` de **`LogisticRegression`**, **`RandomForestClassifier`** y **`HistGradientBoostingClassifier`**.
4. Selección objetiva según **mayor AUROC medio en CV**, desempatando por **menor Brier Score** y **mayor F1** (sin tocar el conjunto de prueba).
5. Calibración de probabilidades en entrenamiento (`CalibratedClassifierCV`) y evaluación única en el conjunto de prueba independiente (`AUROC`, `PR-AUC`, `F1`, sensibilidad, especificidad, precisión, `Brier Score` y matriz de confusión).
6. Exportación completa con `Joblib` (`lab_model_v1.0.0.joblib`) + manifiesto JSON + `SHA-256` para ruta `lab/v1.0.0/lab_model_v1.0.0.joblib` en `sanova-models`.
