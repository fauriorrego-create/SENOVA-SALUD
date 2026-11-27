# Gobernanza de Artefactos de Modelos y Supabase Storage (`sanova-models`)

**Última verificación:** 26/11/2026 | **Tareas SDD relacionadas:** `T15`, `T17`, `T19`.

---

## 1. Configuración real verificada del bucket privado en Supabase Storage

Ejecutado mediante `backend/app/infrastructure/ml/storage_setup.py` y verificado directamente en Supabase PostgreSQL (`storage.buckets` y `storage.objects`):

- **Nombre e ID del bucket:** `sanova-models`
- **Acceso público:** `false` (bucket estrictamente privado).
- **Límite por archivo:** `52 428 800` bytes (`50 MB`, límite exacto del plan gratuito de Supabase; cuota total del plan gratuito `1 GB`).
- **Tipos MIME permitidos:** únicamente `application/octet-stream` (`.pt`, `.joblib`) y `application/json` (manifiestos). Se bloquean imágenes, CSVs, archivos DICOM, PDFs y datasets completos.
- **Seguridad RLS:** Row Level Security activo en `storage.buckets` (`true`) y `storage.objects` (`true`), con **0 políticas** para roles `anon`, `authenticated` o `public`.
- **Acceso exclusivo desde backend:** descarga únicamente vía `PrivateModelArtifactStore` (`backend/app/infrastructure/ml/artifact_store.py`) utilizando variables de entorno exclusivas del backend (`SUPABASE_URL`, `SUPABASE_STORAGE_BUCKET`, `SUPABASE_STORAGE_KEY`). Nunca exponer claves privadas en React (`frontend/`), Git, notebooks ni logs.

---

## 2. Convención obligatoria de rutas versionadas

El validador `validate_versioned_artifact_path()` rechaza cualquier ruta fuera de estas estructuras:

- **Radiografías (PyTorch `state_dict` ~28 MB):**
  - `xray/v1.0.0/xray_model_v1.0.0.pt`
  - `xray/v1.0.0/xray_model_v1.0.0_manifest.json`
- **Laboratorio (Scikit-learn `Joblib` `< 5 MB`):**
  - `lab/v1.0.0/lab_model_v1.0.0.joblib`
  - `lab/v1.0.0/lab_model_v1.0.0_manifest.json`

**Prohibido almacenar en `sanova-models`:** datasets completos (NIH ChestX-ray14, NHANES), radiografías subidas por usuarios o resultados individuales de laboratorio.

---

## 3. Excepción autorizada de Python (`3.14.8` vs Google Colab `3.12/3.13`)

- **Autorización formal del equipo (26/11/2026):** se autoriza el uso de **Python `3.12` o `3.13`** **exclusivamente dentro del entorno gestionado de Google Colab GPU** para el entrenamiento académico de `DenseNet-121`.
- **Entorno obligatorio en el resto del proyecto:** **Python `3.14.8`** se mantiene sin modificaciones en desarrollo local, backend FastAPI, Machine Learning de laboratorio (Scikit-learn `1.9.1`) y entorno productivo (sujeto a verificación en Render).
- **Compatibilidad verificada de pesos:**
  - Para **Deep Learning (`DenseNet-121`)**, Colab exporta únicamente `state_dict` puro de tensores en CPU (`torch.save(cpu_state_dict, ...)`), recargable con `torch.load(..., map_location="cpu", weights_only=True)` y validado con `SHA-256` bajo Python `3.14.8` + PyTorch `2.15.0+cpu`.
  - Para **Machine Learning de laboratorio (`Scikit-learn` + `Joblib`)**, el entrenamiento real se ejecutó localmente bajo **Python `3.14.8` + Scikit-learn `1.9.1` + Joblib `1.6.0`**, garantizando compatibilidad exacta de deserialización.

---

## 4. Compuerta de activación en `ai_models` y `model_metrics`

Ningún modelo se habilita en FastAPI ni en `/api/v1/health` hasta cumplir **los 5 pasos**:
1. Entrenamiento real reproducible y evaluación independiente completada.
2. Revisión humana y aprobación del manifiesto y métricas (versionados en `docs/models/`).
3. Carga del binario aprobado a `sanova-models` en su ruta versionada.
4. Registro de metadatos, `supported_finding_codes` y `artifact_sha256` en `ai_models`, más todas las métricas reales en `model_metrics`.
5. Descarga verificada por `PrivateModelArtifactStore` comprobando `size <= 50 MB` y coincidencia criptográfica `SHA-256` antes de habilitar la inferencia.
