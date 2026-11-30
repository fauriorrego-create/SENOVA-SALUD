# Informe de Correcciones Controladas — SanovaSalud

**Fecha:** 2026-11-30  
**Alcance:** Corrección de `Settings._assemble_database_url`, restauración de `backend/.env.example`, diagnóstico de sincronización de Alembic en Supabase, diagnóstico de artefactos/dependencias de IA y re-ejecución de `pytest`.

---

## 1. Archivos modificados

1. `backend/app/infrastructure/config/settings.py`
2. `backend/tests/unit/test_database_config.py`
3. `backend/.env.example` *(restaurado)*

*(No se modificó `backend/.env`, no se alteraron datos ni políticas RLS en Supabase, y no se ejecutaron migraciones sobre la base de datos remota).*

---

## 2. Descripción de cada modificación

### 2.1 `backend/app/infrastructure/config/settings.py`
- Se incorporó `_explicit_empty_database_url: bool = PrivateAttr(default=False)` y `__init__(self, **values: Any)` para distinguir con precisión entre:
  - **`DATABASE_URL` no proporcionada en código** (incluso si `backend/.env` contiene `DATABASE_URL=` vacío): `_assemble_database_url()` ensambla `postgresql+psycopg://<user>:<password>@<host>:<port>/<db>?sslmode=<mode>` desde `DB_*` codificando credenciales con `urllib.parse.quote(..., safe="")`.
  - **`Settings(database_url="")` explícito en código/pruebas:** `_explicit_empty_database_url` queda en `True`, por lo que `database_url` se mantiene en `""` aunque `backend/.env` tenga variables `DB_*`.
  - **`DATABASE_URL` válida explícita o en `.env`:** se conserva intacta sin sobrescritura.

### 2.2 `backend/tests/unit/test_database_config.py`
- Se añadieron pruebas unitarias para cubrir los tres escenarios:
  - `test_settings_assembles_encoded_database_url_from_db_components`
  - `test_settings_respects_explicit_empty_database_url_over_db_components`
  - `test_settings_preserves_explicit_database_url_over_db_components`

### 2.3 `backend/.env.example`
- Restaurado con las 19 variables requeridas (`APP_ENV`, `APP_NAME`, `APP_VERSION`, `CORS_ORIGINS`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_SSL_MODE`, `DATABASE_URL` comentada como opcional, `DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, `DB_CONNECT_TIMEOUT`, `MODEL_PATH`, `SUPABASE_URL`, `SUPABASE_STORAGE_BUCKET`, `SUPABASE_STORAGE_KEY`, `MAX_UPLOAD_SIZE_MB`) usando exclusivamente valores ficticios y seguros.

---

## 3. Pruebas ejecutadas

- `backend\.venv\Scripts\python.exe -m app.infrastructure.database.connection_check`
- `backend\.venv\Scripts\alembic.exe current`
- `backend\.venv\Scripts\python.exe -m pytest -v` (32 pruebas en total: unitarias, integración y arquitectura)

---

## 4. Resultados reales

- **`connection_check`:** `Database status: operational — Conexión segura a PostgreSQL verificada correctamente.`
- **`alembic current`:** Conecta sin error a Supabase y devuelve vacío (no existe `public.alembic_version`).
- **`pytest -v`:** **30 aprobadas, 2 fallidas** (de 32 pruebas):
  - **Corregidas y APROBADAS:**
    - `test_unconfigured_catalog_and_analysis_endpoints_return_controlled_503` → **PASSED**
    - `test_health_endpoint_reports_real_unconfigured_state` → **PASSED**
    - Todas las pruebas de arquitectura (`test_architecture_boundaries.py`), ORM/repositorios (`test_orm_schema_and_repositories.py`) y configuración (`test_database_config.py`, 8/8) → **PASSED**
  - **Fallidas (pendientes de autorización en Supabase o artefactos IA locales):**
    1. `test_supabase_live_schema_rls_models_and_end_to_end_inference`: falla porque `alembic_version` aún no existe en `public` (requiere autorización para `alembic stamp 20261126_0001`).
    2. `test_lab_domain_rules_exact_thresholds_context_missing_and_decision_limits`: falla en `assert readiness["sha256_verified"] is True` porque `machine_learning/models/lab_model_v1.0.0.joblib` no está en disco.

---

## 5. Problemas pendientes

1. Sincronizar `public.alembic_version` en Supabase con la revisión `20261126_0001` y habilitar RLS sobre esa tabla.
2. Instalar dependencias de `backend/requirements-inference.txt` y proveer los artefactos `xray_model_v1.0.0.pt` y `lab_model_v1.0.0.joblib`.

---

## 6. Estado de Alembic (Diagnóstico previo a autorización)

- `backend/alembic.ini`: configurado sin credenciales fijas (`sqlalchemy.url =`).
- `backend/migrations/env.py`: obtiene `DATABASE_URL` desde `Settings()` + `normalize_database_url(...)` usando Psycopg 3.
- `backend/migrations/versions/20261126_0001_initial_sanova_schema.py`: define exactamente las **9 tablas** (`modules`, `xray_types`, `xray_findings`, `lab_tests`, `lab_parameters`, `reference_ranges`, `ai_models`, `model_metrics`, `technical_events`), sus índices, restricciones `CHECK`/`UNIQUE`/`FK` y el bloqueo RLS (*default-deny*) + `REVOKE ALL` para `anon` y `authenticated`.
- **Coincidencia verificada:** El esquema desplegado en Supabase coincide exactamente con `20261126_0001`.
- **Operación propuesta (requiere tu autorización):**
  1. Ejecutar `alembic stamp 20261126_0001` (solo crea/actualiza `public.alembic_version` sin recrear ni eliminar tablas).
  2. Habilitar RLS en la nueva tabla de control para cumplir con `test_supabase_live_schema_rls_models_and_end_to_end_inference`:
     ```sql
     ALTER TABLE public.alembic_version ENABLE ROW LEVEL SECURITY;
     REVOKE ALL ON TABLE public.alembic_version FROM anon, authenticated;
     ```

---

## 7. Estado de los modelos de IA

- **Registro en BD (`public.ai_models`):** Ambos modelos están registrados como `active`:
  - `torchxrayvision-densenet121-res224-all` (`v1.0.0`, SHA-256 `8288e718fd81edc46246e61291550b904a720915a8c962f0fe2010152bba3908`, artefacto esperado `xray_model_v1.0.0.pt`).
  - `sanova_lab_hba1c_pattern_nhanes` (`v1.0.0`, SHA-256 `25db27d819f5db2788ba672b5e141e437ea76c5b86f7a51e00a864e3d85059cb`, artefacto esperado `lab_model_v1.0.0.joblib`).
- **Estado actual en runtime:** `unavailable` (manejo controlado con HTTP `503` en `/api/v1/xray/analyze` y motor determinista activo en `/api/v1/lab-results/analyze`).
- **Causas:**
  1. Faltan los archivos `xray_model_v1.0.0.pt` y `lab_model_v1.0.0.joblib` en `machine_learning/models/` (o `MODEL_PATH`) y tampoco están configurados `SUPABASE_URL` / `SUPABASE_STORAGE_KEY` para descargarlos desde el bucket privado `sanova-models`.
  2. Faltan las dependencias de `backend/requirements-inference.txt` (`torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`, `opencv-python-headless==5.1.0.95`, `numpy==2.5.4`, `pandas==3.1.1`, `scikit-learn==1.9.1`, `joblib==1.6.0`).

---

## 8. Riesgos que todavía existan

- **Proyecto aún NO apto para producción con inferencia IA completa:** mientras falten los artefactos `.pt`/`.joblib`, las librerías de `requirements-inference.txt` y la sincronización de `alembic_version`, `/api/v1/health` seguirá en `degraded` y 2 pruebas de `pytest` seguirán fallando.
- **CORS / modo desarrollo:** `backend/.env` tiene `APP_ENV=development` y `CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173`; deberán actualizarse al dominio real en despliegue.

---

## 9. Comandos necesarios para continuar

1. **Sincronizar Alembic (cuando autorices modificar `alembic_version` en Supabase):**
   ```powershell
   cd backend
   .\.venv\Scripts\alembic.exe stamp 20261126_0001
   .\.venv\Scripts\alembic.exe current
   ```
   Y en Supabase SQL Editor:
   ```sql
   ALTER TABLE public.alembic_version ENABLE ROW LEVEL SECURITY;
   REVOKE ALL ON TABLE public.alembic_version FROM anon, authenticated;
   ```

2. **Instalar dependencias de inferencia IA (si se activará inferencia en este entorno):**
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe -m pip install -r requirements-inference.txt
   ```

3. **Proveer artefactos verificados por SHA-256:**
   - Colocar `xray_model_v1.0.0.pt` y `lab_model_v1.0.0.joblib` en `machine_learning/models/` (o configurar `MODEL_PATH`), o subirlos al bucket privado `sanova-models` configurando `SUPABASE_URL` y `SUPABASE_STORAGE_KEY` en `backend/.env`.

4. **Re-ejecutar la suite completa tras completar los pasos anteriores:**
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe -m pytest -v
   ```
