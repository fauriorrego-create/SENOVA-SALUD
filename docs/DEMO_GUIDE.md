# Guía de demostración y despliegue académico — Sanova

Esta guía resume cómo iniciar, presentar y verificar el prototipo académico **Sanova** durante las dos exposiciones planificadas, con resultados medidos reales, ejemplos autorizados, recuperación ante errores y evaluación técnica de despliegue en **Vercel**, **Render** y **Supabase**.

---

## 1. Requisitos previos verificados
- **Python:** `3.14.8` (64 bits, entorno `backend/.venv` con `requirements.txt` y `requirements-inference.txt`).
- **Node.js / npm:** `24.13.1` / `11.10.0`.
- **Base de datos:** Supabase PostgreSQL `17.12` (TLS `sslmode=require`, `9` tablas migradas `20261126_0001`, RLS activo, catálogos y modelos registrados).
- **Artefactos locales verificados por `SHA-256` (excluidos de Git en `machine_learning/models/`):**
  - `xray_model_v1.0.0.pt` — `TorchXRayVision densenet121-res224-all` (`27.12 MB`, Apache-2.0, `weights_only=True`).
  - `lab_model_v1.0.0.joblib` — `Logistic Regression` calibrada (`3.69 KB`, `CDC NHANES 2021–2023`, solo demostración controlada).

---

## 2. Comandos de inicio local (Windows PowerShell)

### Terminal 1 — Backend FastAPI (`http://127.0.0.1:8000`)
```powershell
Push-Location backend
.\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000 --reload
Pop-Location
```
- **Verificación rápida:** abrir `http://127.0.0.1:8000/api/v1/health` (debe responder `"status": "operational"` con los 5 subsistemas en `"operational"`).
- **Swagger UI (solo desarrollo):** `http://127.0.0.1:8000/docs`.

### Terminal 2 — Frontend React + Vite (`http://127.0.0.1:5173`)
```powershell
npm --prefix frontend run dev
```
- Abrir `http://127.0.0.1:5173/` en navegador moderno.
- Verificar en la barra superior la insignia verde **`Sistema operativo`** y abrir el desplegable para mostrar los 5 subsistemas diferenciados (`API REST`, `Base de datos`, `Reglas de laboratorio`, `Modelo ML laboratorio`, `Modelo DL radiografías`).

> **Importante:** si reinstala dependencias en `backend/.venv`, reinicie la terminal de Uvicorn para cargar los paquetes actualizados.

---

## 3. Guión recomendado para la presentación en vivo

### Parte A — Página principal (`/`)
1. Mostrar los **dos módulos autorizados** (Radiografías y Laboratorio), el aviso visible de responsabilidad médica y el popover de disponibilidad en tiempo real.

### Parte B — Módulo de radiografías (`/xray-analysis`)
1. Cargar una muestra pública autorizada con un clic desde el panel lateral (**`Muestras públicas de demostración (NIH / TorchXRayVision - adultos)`**):
   - **`Tórax PA #1`** (`frontend/public/demo-xrays/sample_chest_xray_01.png`, origen público NIH CC0 / `mlmed/torchxrayvision` `00000001_000.png`).
   - **`Tórax PA #2`** (`frontend/public/demo-xrays/sample_chest_xray_02.png`, origen público NIH CC0 / `mlmed/torchxrayvision` `00027426_000.png`).
2. Demostrar el visor interactivo (zoom, ajuste, vista ampliada), el campo temporal de edad (días/meses/años) con detección automática de grupo poblacional (`Adulto`) y el selector de tipo de estudio cargado desde Supabase (`Radiografía de tórax PA (adultos y adultos mayores)`).
3. Presionar **`Analizar radiografía`**:
   - Ejecuta el flujo real `React → Axios → FastAPI → Pillow (eliminación EXIF) → OpenCV ([-1024, 1024], 224×224) → PyTorch DenseNet-121`.
   - Muestra el **gráfico comparativo oscuro de puntuaciones del modelo** y los **4 hallazgos exactos autorizados** (`Cardiomegalia`, `Derrame pleural`, `Neumotórax`, `Neumonía`), marcados explícitamente como **no calibrados**, junto con versión (`torchxrayvision-densenet121-res224-all · v1.0.0`), limitaciones y aviso médico.
4. **Control responsable pediátrico y neonatal:** cambiar la edad temporal a `7` años (o `10` días) para mostrar cómo Sanova clasifica automáticamente el grupo (`Niño` / `Recién nacido`), cambia el estudio a pediátrico/neonatal, mantiene el visor clínico completamente funcional y desactiva honestamente la inferencia automatizada (`Modo de inspección visual clínica`, bloqueado también en backend con `HTTP 503`).
5. Opcional: subir un archivo `.pdf` para demostrar el rechazo controlado (`HTTP 415` / validación frontend).

### Parte C — Módulo de laboratorio (`/lab-analysis`)
1. **Motor principal determinista con 5 grupos poblacionales:**
   - Seleccionar **Hemograma básico** o **Perfil metabólico, renal y lipídico** (cargados en vivo desde Supabase con `74` referencias verificadas `2026.2-multigrupo-nih-nhlbi-ada`).
   - Ingresar una edad temporal en **días, meses o años** para mostrar la detección automática del grupo poblacional (`Recién nacido`, `Niño`, `Adolescente`, `Adulto` o `Adulto mayor`) y el ajuste automático del contexto de referencia.
   - En la pestaña **`Ejemplos de reglas por grupo etario (0–110)`**, demostrar:
     - **`Recién nacido · 10 días (Hemograma)`**: clasificación neonatal con rangos hematológicos propios.
     - **`Recién nacido · 10 días (Perfil metabólico — transparencia)`**: evalúa creatinina neonatal (`0.3–1.0 mg/dL`) e informa honestamente **`Sin rango verificado`** para glucosa/lípidos en ayunas sin inventar valores.
     - **`Niño · 8 años (Perfil metabólico NHLBI)`**: aplica límites pediátricos NHLBI (`< 170` / `< 75 mg/dL`).
2. **Demostración académica controlada de Machine Learning (`Demo Machine Learning (NHANES 18–80)`):**
   - Ejecutar **`Caso sintético 2 · Adulto 54 años`**: muestra reglas deterministas (tarjetas KPI + barras visuales + tabla) y bloque separado de **Logistic Regression calibrada (NHANES)** con índice estadístico continuo (`48.4%`), sin clasificación binaria ni bandas arbitrarias, junto con advertencias explícitas sobre edad (`18–80`), confusión por estatinas y ausencia de validación externa en Colombia.
   - Ejecutar **`Caso sintético 3 · Adulto 85 años (> 80)`**: demuestra que las reglas deterministas siguen activas mientras el modelo ML responde **`Fuera del rango etario`** bloqueando extrapolaciones por encima del límite censurado de NHANES.

---

## 4. Tiempos de respuesta y consumo real de memoria (medidos en local)

Mediciones realizadas en el proceso real de Uvicorn (Python `3.14.8`, CPU local, conectado en vivo a Supabase PostgreSQL TLS):

| Operación / Estado | Tiempo en frío (1.ª llamada) | Tiempo en caliente | Umbral `RNF-001` |
|---|---|---|---|
| `POST /api/v1/xray/analyze` (512×512 PNG + DenseNet-121 CPU + Supabase) | `2.58 s` | `2.55 s` (inferencia pura CPU: `71–132 ms`) | `≤ 15 s` (cumple) |
| `POST /api/v1/lab-results/analyze` (solo reglas deterministas) | — | `1.42 s` (incluye consulta/evento Supabase) | `≤ 3 s` (cumple) |
| `POST /api/v1/lab-results/analyze` (reglas + demo ML NHANES) | `4.84 s` (importación inicial Pandas/Sklearn) | `2.35 s` | `≤ 3 s` en caliente |

| Estado del trabajador Uvicorn | Memoria RAM (Working Set real) |
|---|---|
| Reposo (FastAPI + SQLAlchemy + Supabase Pooler) | `106.85 MB` |
| Después de cargar PyTorch + Torchvision + OpenCV + `DenseNet-121` | `464.54 MB` |
| Después de cargar **ambos modelos** (`DenseNet-121` + `Scikit-learn/Pandas`) | **`566.76 MB`** |

---

## 5. Evaluación técnica de despliegue gratuito (Vercel / Render / Supabase)

- **Supabase Free (PostgreSQL `17.12` + Storage privado `sanova-models`):** **100 % viable y operativo.** Ambos artefactos caben en el límite de `50 MB/archivo` (`xray_model_v1.0.0.pt` = `27.12 MB`, `lab_model_v1.0.0.joblib` = `3.69 KB`).
- **Vercel Free (Frontend React/Vite):** **100 % viable.** El bundle compilado (`dist/`, `810.15 kB` JS / `250.34 kB` gzip) se construye en `< 1 s` (`707 ms`) y requiere únicamente configurar `VITE_API_BASE_URL` y reescritura SPA hacia `index.html`.
- **Render Free Tier (Backend FastAPI — límite estricto `512 MB` RAM + cold starts de `~50 s`):** **NO viable con PyTorch CPU + Scikit-learn/Pandas simultáneos en un solo contenedor gratuito.** La medición empírica del proceso Uvicorn con ambos modelos cargados alcanza **`566.76 MB`**, lo que provoca terminación por falta de memoria (`OOMKill`) en el plan gratuito de `512 MB` (además del tiempo de despertar en frío durante una presentación en vivo).
- **Recomendación oficial para las 2 presentaciones académicas:** ejecutar **Frontend y Backend en local** conectados en tiempo real a **Supabase PostgreSQL TLS** (latencia estable de `1.4–2.1 s`, cero riesgo de `OOMKill` o cold start). Si más adelante se desea publicar el backend en la nube, se requiere **Render Starter (`2 GB` RAM)** o migrar la inferencia de `DenseNet-121` a `ONNX Runtime` sin instalar `torch` en el servidor.

---

## 6. Recuperación rápida ante errores durante la demostración
1. **Insignia roja `Sistema no disponible`:** confirmar que la Terminal 1 (`uvicorn`) sigue activa en `127.0.0.1:8000` y pulsar **`Verificar disponibilidad`** en el banner o en el popover superior.
2. **Modelo radiográfico o demo ML marcados como `No disponible`:** comprobar que existen `machine_learning/models/xray_model_v1.0.0.pt` y `lab_model_v1.0.0.joblib`, o regenerar el modelo radiográfico y su registro con:
   ```powershell
   .\backend\.venv\Scripts\python.exe machine_learning\training\download_pretrained_xray_model.py
   Push-Location backend; .\.venv\Scripts\python.exe -m app.infrastructure.database.seed_models; Pop-Location
   ```
3. **Limpieza entre casos de prueba:** presionar **`Nuevo análisis`** en cualquiera de los dos módulos (revoca `ObjectURL` y limpia estado en memoria; nunca se usa `localStorage` ni `sessionStorage`).
