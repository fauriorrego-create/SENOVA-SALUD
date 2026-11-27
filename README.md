# Sanova

## Descripción
Sanova es un prototipo académico web del sector salud que utiliza Machine Learning, Deep Learning y visión artificial para apoyar el análisis orientativo de **radiografías de tórax (rayos X)** y **resultados de laboratorio**, sin sustituir el diagnóstico médico profesional.

## Funcionalidades principales (alcance estrictamente autorizado)
1. **Análisis de radiografías (rayos X):** ingreso temporal de edad en días, meses o años con detección automática de grupo poblacional, validación binaria/EXIF, visor clínico interactivo (zoom, desplazamiento, vista ampliada), `4` tipos de estudio desde Supabase (`PA`, `AP`, `Pediátrico` y `Neonatal`) e inferencia real CPU con `TorchXRayVision densenet121-res224-all` (Apache-2.0) restringida a **adultos y adultos mayores (`≥ 18` años)** sobre **4 hallazgos exactos** (Neumonía, Neumotórax, Cardiomegalia y Derrame pleural). Para recién nacidos, niños y adolescentes se habilita el visor completo informando honestamente que no existe análisis automatizado validado.
2. **Análisis de resultados de laboratorio:** motor principal determinista con cobertura de **5 grupos poblacionales** (recién nacidos, niños, adolescentes, adultos y adultos mayores), edad en días/meses/años y **`74` intervalos/límites clínicos verificados** en PostgreSQL (`MedlinePlus NIH/NLM`, `ADA`, `NCEP ATP III`, `NHLBI Pediátrico`), con reporte transparente `"Sin rango verificado"` cuando un examen no aplica a la edad (p. ej. lípidos/glucosa en ayunas en recién nacidos). Incluye dentro del mismo módulo una **demostración académica controlada de Machine Learning** (`Logistic Regression` calibrada en `CDC NHANES 2021–2023`, estrictamente acotada a `18–80` años, salida continua sin clasificación binaria ni bandas arbitrarias).

## Tecnologías verificadas
- **Frontend:** React `19.3.1`, TypeScript `7.0.2`, Vite `8.4.0`, Material UI `9.6.0`, React Router `7.18.7`, Axios `1.21.1`, Vitest `5.1.2` (Node.js `24.13.1`, npm `11.10.0`).
- **Backend e inferencia (unificados en Python `3.14.8`):** FastAPI `0.165.0`, Uvicorn `0.54.0`, Pydantic `2.14.4`, Python Multipart `0.0.34`, SQLAlchemy `2.1.9`, Psycopg `3.3.9`, Alembic `1.20.1`, PyTorch `2.15.0+cpu`, Torchvision `0.29.2+cpu`, OpenCV Headless `5.1.0.95`, Pillow `13.0.0`, Scikit-learn `1.9.1`, Pandas `3.1.1`, NumPy `2.5.4`, Joblib `1.6.0`, Pytest `9.2.0`.
- **Base de datos:** PostgreSQL `17.12` en Supabase (`9` tablas migradas `20261126_0001`, RLS activo en todas las tablas, bucket privado `sanova-models` `≤ 50 MB`, catálogos verificados y registro en `ai_models`/`model_metrics` diferenciando benchmarks de terceros `pub_*` vs evaluación propia `own_*`).
- **Despliegue y demostración:** ejecución local recomendada para las 2 presentaciones académicas (conectada a Supabase TLS); análisis técnico de Vercel y limitación `512 MB` RAM de Render Free documentado en [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md).

## Arquitectura
- **Frontend:** Feature Architecture (`frontend/src/{app,features/{home,xray-analysis,lab-analysis},shared,assets}` y `frontend/tests/`).
- **Backend:** Clean Architecture (`backend/app/{domain,application,infrastructure,presentation,main.py}` y `backend/tests/`), validada mediante pruebas AST.
- **Modelos y experimentación:** `machine_learning/{datasets,notebooks,training,evaluation,models,tests}` (artefactos `.pt`/`.joblib` excluidos de Git y verificados por `SHA-256`; manifiestos versionados en `docs/models/`).
- **Comunicación:** API REST versionada (`/api/v1`) documentada con Swagger UI y OpenAPI.

## Documentación SDD y guías
- [CONSTITUTION.md](docs/CONSTITUTION.md)
- [PROJECT_SPEC.md](docs/PROJECT_SPEC.md)
- [PLAN.md](docs/PLAN.md)
- [TASKS.md](docs/TASKS.md)
- [DEMO_GUIDE.md](docs/DEMO_GUIDE.md) (guía paso a paso para las 2 presentaciones académicas)
- Manifiestos de modelos: [xray_txrv_densenet121_v1.0.0_manifest.json](docs/models/xray_txrv_densenet121_v1.0.0_manifest.json), [lab_model_v1.0.0_manifest.json](docs/models/lab_model_v1.0.0_manifest.json) y [lab_model_v1.0.0_diagnostics.json](docs/models/lab_model_v1.0.0_diagnostics.json)

## Requisitos previos
- Python `3.14.8` (64 bits)
- Node.js `24.13.1` y npm `11.10.0`
- Git `2.55+`

## Configuración y ejecución local (Windows PowerShell)

### 1. Frontend (`frontend/`)
```powershell
npm --prefix frontend install
npm --prefix frontend run dev
```
- URL local del frontend: `http://127.0.0.1:5173/`
- Compilación de producción: `npm --prefix frontend run build`
- Pruebas automatizadas: `npm --prefix frontend test`

### 2. Backend e inferencia (`backend/`)
```powershell
Copy-Item backend\.env.example backend\.env
python -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt -r backend\requirements-inference.txt
.\backend\.venv\Scripts\python.exe machine_learning\training\download_pretrained_xray_model.py
Push-Location backend
.\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000 --reload
Pop-Location
```
- URL base local del backend: `http://127.0.0.1:8000`
- Estado de salud (5 subsistemas): `http://127.0.0.1:8000/api/v1/health`
- Swagger UI (solo desarrollo): `http://127.0.0.1:8000/docs`
- Pruebas automatizadas:
```powershell
.\backend\.venv\Scripts\pytest.exe -c backend\pytest.ini backend\tests -v
```

### 3. Migraciones, catálogos y registro de modelos en Supabase
Con `DATABASE_URL` configurada localmente en `backend/.env` (`sslmode=require`):
```powershell
.\backend\.venv\Scripts\alembic.exe -c backend\alembic.ini upgrade head
Push-Location backend
.\.venv\Scripts\python.exe -m app.infrastructure.database.seed_catalogs
.\.venv\Scripts\python.exe -m app.infrastructure.database.seed_models
Pop-Location
```

### 4. Entorno independiente de Machine Learning (`machine_learning/`)
```powershell
python -m venv machine_learning\.venv
.\machine_learning\.venv\Scripts\python.exe -m pip install -r machine_learning\requirements.txt
.\machine_learning\.venv\Scripts\pytest.exe machine_learning\tests -v
```

## Variables de entorno
- **Frontend (`frontend/.env.example`):** `VITE_API_BASE_URL`
- **Backend (`backend/.env.example`):** `APP_ENV`, `APP_NAME`, `APP_VERSION`, `CORS_ORIGINS`, `DATABASE_URL`, `DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, `DB_CONNECT_TIMEOUT`, `DB_SSL_MODE`, `MODEL_PATH`, `SUPABASE_URL`, `SUPABASE_STORAGE_BUCKET`, `SUPABASE_STORAGE_KEY`, `MAX_UPLOAD_SIZE_MB`

> No almacene credenciales reales, archivos `.env`, datos médicos ni binarios `.pt`/`.joblib` en Git.

## Estado actual y limitaciones
- **Avance SDD:** `31 / 38` tareas completadas (`T01`–`T09`, `T11`–`T14`, `T16`–`T28`, `T30`–`T33`, `T36`); `55 / 55` pruebas automatizadas aprobadas (`29` Pytest backend con integración real a Supabase e inferencia E2E multigrupo, `12` Pytest ML y `14` Vitest frontend) + compilación Vite (`707 ms`) + QA visual E2E en `360 px`, `768 px`, `1024 px` y `1440 px` (`0 px` overflow, `0` errores de consola).
- **Radiografías:** inferencia real operativa con `TorchXRayVision densenet121-res224-all` preentrenado (Apache-2.0, `weights_only=True`, `27.12 MB`) restringida exclusivamente a adultos y adultos mayores (`≥ 18` años); radiografías pediátricas y neonatales operan en modo solo visor clínico sin extrapolación. El entrenamiento propio en Google Colab/Kaggle fue cancelado; las métricas registradas (`pub_*`) corresponden a benchmarks publicados de terceros y las puntuaciones no son probabilidades clínicas calibradas.
- **Laboratorio:** motor principal determinista con `74` referencias verificadas en 5 grupos poblacionales (`2026.2-multigrupo-nih-nhlbi-ada`); la demostración ML (`lab_model_v1.0.0.joblib`, `AUROC prueba = 0.7500` en NHANES `2021–2023`) solo se activa explícitamente en casos sintéticos de `18–80` años, con bloqueo `< 18` y `> 80`, advertencia de confusión por estatinas y ausencia de validación externa en Colombia.
- **Despliegue:** pendiente despliegue público en Vercel/Render (`T34`, `T37`); la RAM medida en local con ambos modelos cargados es `566.76 MB` (supera el límite de `512 MB` de Render Free; detalles en [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md)).

## Responsabilidad médica
Sanova es un prototipo académico de apoyo orientativo. Sus resultados no constituyen diagnósticos médicos definitivos, evaluaciones clínicas ni prescripciones, y el sistema no almacena permanentemente datos médicos individuales.
