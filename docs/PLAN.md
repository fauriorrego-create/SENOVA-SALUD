# PLAN.md — Sanova
**Etapa SDD:** 3. Planificación.
**Proyecto:** Sanova | **Sector:** Salud
**Versión:** 1.4
**Responsable:** Equipo de desarrollo Sanova
**Fecha:** 26/11/2026
**Estado:** Aprobado (prototipo académico integrado)

## 1. Objetivo del plan
Establecer la estrategia técnica para desarrollar Sanova mediante Machine Learning, Deep Learning y visión artificial, respetando los requisitos y restricciones aprobados.
**Resultado técnico esperado:** aplicación web para analizar radiografías y resultados de laboratorio, proporcionando información orientativa sin sustituir el diagnóstico médico.

## 2. Documentos de referencia
- CONSTITUTION.md: principios, tecnologías y restricciones.
- PROJECT_SPEC.md: requisitos, alcance y criterios de aceptación.
- Decisiones técnicas aprobadas durante la clarificación.
**Versión de la especificación utilizada:** 1.9.

## 3. Tecnologías y dependencias

| Tecnología | Propósito | Versión |
|---|---|---|
| React, TypeScript, Vite y Material UI | Frontend web. | 19.3.1, 7.0.2, 8.4.0, 9.6.0 |
| Python, FastAPI y Uvicorn | Backend y API REST. | 3.14.8, 0.165.0, 0.54.0 |
| Axios, Swagger UI y OpenAPI | Comunicación y documentación. | Axios 1.21.1, OpenAPI 3.1 |
| Scikit-learn y Joblib | Machine Learning para laboratorio, según método aprobado. | 1.9.1, 1.6.0 |
| PyTorch y Torchvision | Deep Learning para radiografías. | 2.15.0+cpu, 0.29.2+cpu |
| OpenCV y Pillow | Procesamiento de imágenes. | 5.1.0.95 (headless), 13.0.0 |
| NumPy y Pandas | Procesamiento de datos. | 2.5.4, 3.1.1 |
| Pydantic y Python Multipart | Validación de solicitudes. | 2.14.4, 0.0.34 |
| PostgreSQL y Supabase | Base de datos. | PostgreSQL 17.12 (Supabase) |
| SQLAlchemy, Psycopg y Alembic | Persistencia y migraciones. | 2.1.9, 3.3.9, 1.20.1 |
| Pytest y Vitest | Pruebas automatizadas. | 9.2.0, 5.1.2 |
| Git, GitHub, VS Code y Antigravity | Desarrollo y control de versiones. | Git 2.55.0, Jupyter 7.6.5 |
| Vercel y Render | Despliegue. | Node 24.x, Python 3.14 |

**Dependencias:** Node.js, npm, pip, venv y Jupyter Notebook; registrar versiones compatibles antes de instalar.
**Justificación:** tecnologías adecuadas para aplicaciones web modulares, procesamiento médico, entrenamiento de modelos y comunicación segura.

## 4. Arquitectura técnica
**Arquitectura seleccionada:** cliente-servidor con Feature Architecture en frontend y Clean Architecture en backend.
**Justificación:** separar responsabilidades, facilitar mantenimiento, escalabilidad, seguridad y pruebas.
**Componentes:**
1. Frontend: vistas, formularios, navegación, servicios y resultados.
2. Backend: dominio, casos de uso, infraestructura y presentación.
3. Inteligencia artificial: entrenamiento, evaluación, preprocesamiento e inferencia.
4. Base de datos: catálogos, referencias y metadatos técnicos.
**Comunicación:** React → Axios → FastAPI mediante HTTPS, JSON y multipart/form-data; backend → Supabase mediante TLS.
**Dependencias internas:** presentation → application → domain; infrastructure implementa interfaces del dominio. La inferencia se ejecuta exclusivamente en backend.

## 5. Estructura de carpetas

    Sanova/
    ├── frontend/src/ (app/, features/, shared/, assets/)
    │   └── features/ (home/, xray-analysis/, lab-analysis/)
    ├── frontend/tests/
    ├── backend/app/ (domain/, application/, infrastructure/, presentation/, main.py)
    ├── backend/ (migrations/, tests/, requirements.txt, alembic.ini)
    ├── machine_learning/ (datasets/, notebooks/, training/, evaluation/, models/)
    ├── docs/ (CONSTITUTION.md, PROJECT_SPEC.md, PLAN.md, TASKS.md)
    ├── README.md
    └── .gitignore

Crear únicamente las carpetas necesarias, respetando las arquitecturas aprobadas.

## 6. Responsabilidad de los módulos
### Módulo 1. Análisis de radiografías (rayos X)
- **Responsabilidad:** identificar posibles hallazgos radiográficos mediante Deep Learning y visión artificial.
- **Entradas:** imágenes JPG o PNG válidas, según límites aprobados.
- **Procesamiento:** validación, eliminación de metadatos, normalización e inferencia.
- **Salidas:** hallazgos orientativos, puntuación, versión del modelo y limitaciones.
- **Requisitos relacionados:** RF-011 a RF-016.

### Módulo 2. Análisis de resultados de laboratorio
- **Responsabilidad:** interpretar valores e identificar posibles alteraciones.
- **Entradas:** tipo de prueba, valores, unidades y contexto de referencia.
- **Procesamiento:** validación, comparación con intervalos y análisis mediante reglas verificadas y ML cuando corresponda.
- **Salidas:** clasificación de valores e interpretación orientativa.
- **Requisitos relacionados:** RF-023 a RF-028.

## 7. Flujo de procesamiento
1. El usuario selecciona uno de los dos módulos.
2. El frontend recibe y valida los datos o imágenes.
3. Axios envía la solicitud a la API REST de FastAPI.
4. El backend valida, preprocesa y consulta referencias cuando corresponda.
5. El modelo o método aprobado ejecuta el análisis.
6. La API devuelve resultados, limitaciones y advertencias.
7. El frontend presenta los resultados; el backend elimina temporales incluso ante errores y la interfaz limpia los datos al salir o reiniciar.
**Entrenamiento:** seleccionar datasets autorizados y anonimizados, separar entrenamiento, validación y prueba sin fuga de datos; evaluar, documentar y versionar artefactos con SHA-256.
**Modelos integrados (prototipo académico):** `TorchXRayVision densenet121-res224-all` preentrenado (Apache-2.0, `weights_only=True`, 4 hallazgos exactos) restringido a adultos y adultos mayores (`≥ 18` años; pediátrico/neonatal solo visor clínico sin extrapolación); reglas deterministas verificadas (`74` intervalos en 5 grupos poblacionales) como motor principal y `Logistic Regression` calibrada (`CDC NHANES 2021–2023`, `18–80` años) únicamente en demostración académica controlada para laboratorio.

## 8. Diseño de datos

| Dato | Tipo | Origen | Destino |
|---|---|---|---|
| Radiografía | Imagen | Usuario | Procesamiento temporal |
| Resultados de laboratorio | Decimal y texto | Usuario | Procesamiento temporal |
| Catálogos y parámetros | Registros | PostgreSQL | Backend |
| Intervalos de referencia | Decimal y texto | Fuentes verificadas | PostgreSQL |
| Modelos entrenados | Artefactos | Entrenamiento | Backend |
| Métricas y eventos técnicos | Registros | Sistema | PostgreSQL |

**Persistencia:** PostgreSQL en Supabase; tablas propuestas: modules, xray_types, xray_findings, lab_tests, lab_parameters, reference_ranges, ai_models, model_metrics y technical_events.
**Validaciones:** formatos, tamaños, unidades, integridad referencial, campos obligatorios y referencias contextualizadas. No almacenar información médica individual.
**Relaciones:** `modules` 1:N `xray_types`, `lab_tests`, `ai_models` y `technical_events`; `xray_types` 1:N `xray_findings` y `ai_models` (`SET NULL`); `lab_tests` 1:N `lab_parameters` 1:N `reference_ranges`; `ai_models` 1:N `model_metrics` y compatibilidad de hallazgos por versión vía `supported_finding_codes`.
**Migraciones:** aprobar esquema, claves y restricciones; aplicar Alembic, verificar conexión, respaldo y recuperación antes de producción.

## 9. Diseño de interfaz
**Tipo:** aplicación web responsive, accesible y en español.

| Pantalla | Elementos | Funcionalidad |
|---|---|---|
| Inicio | Presentación y navegación | Acceder a los módulos. |
| Radiografías | Carga, vista previa y resultados | Analizar imágenes. |
| Laboratorio | Selector, formulario y resultados | Interpretar valores. |

**Flujo:** seleccionar módulo → ingresar información → validar → analizar → visualizar resultados → iniciar nuevo análisis.
Utilizar componentes reutilizables, alertas, indicadores de carga y advertencias médicas.
**Estado y rutas:** useState, hooks y Context no sensible; /, /xray-analysis y /lab-analysis. No persistir datos médicos en el navegador.

## 10. Estrategia de implementación
- **Fase 1. Preparación:** aprobar documentos SDD, crear repositorio, configurar entornos, arquitecturas y conexión a Supabase. **Entregable:** estructura inicial operativa.
- **Fase 2. Desarrollo:** diseñar BD, preparar datasets, entrenar y evaluar modelos, implementar casos de uso y API REST. **Entregable:** backend y modelos funcionales.
- **Fase 3. Integración:** desarrollar frontend, conectar API, modelos y persistencia. **Entregable:** dos módulos integrados.
- **Fase 4. Validación:** ejecutar pruebas funcionales, seguridad, rendimiento, privacidad y evaluación de modelos. **Entregable:** evidencias y correcciones.
- **Fase 5. Entrega:** desplegar frontend en Vercel y backend en Render, verificar Supabase y actualizar documentación. **Entregable:** prototipo publicado y documentado.

## 11. Estrategia de pruebas
- **Unitarias:** Pytest y Vitest para validadores, preprocesamiento, reglas y componentes.
- **Integración:** API, modelos, repositorios, Supabase y comunicación frontend-backend.
- **Funcionales:** flujos completos de ambos módulos, navegación y limpieza de datos.
- **Errores:** archivos inválidos, unidades incompatibles, modelos ausentes, fallos de BD y recuperación.

| Requisito | Tipo de prueba | Evidencia esperada |
|---|---|---|
| RF-001 a RF-005 | Funcional | Navegación, validaciones y estados correctos. |
| RF-011 a RF-016 | Unitaria y funcional | Procesamiento radiográfico correcto. |
| RF-023 a RF-028 | Unitaria y funcional | Interpretación según referencias. |
| RF-029 a RF-034 | Integración y errores | API disponible y excepciones controladas. |
| RF-035 a RF-037 | Integración | Persistencia y conexión verificadas. |
| RNF-001 a RNF-020 | Calidad y seguridad | Indicadores y restricciones verificadas. |

Evaluar modelos con datos independientes; documentar métricas, limitaciones y evidencias según los casos de prueba de PROJECT_SPEC.md.
**Indicadores propuestos:** radiografías ≤ 15 s, laboratorio ≤ 3 s; medir concurrencia, memoria y cobertura. Evaluar sensibilidad, especificidad, F1 y AUROC cuando correspondan; aprobar umbrales antes de aceptación.

## 12. Seguridad y manejo de errores
- **Riesgos:** exposición de datos médicos, archivos maliciosos, credenciales, resultados incorrectos y fallos de conexión.
- **Validaciones:** formatos, tamaños, integridad, unidades, solicitudes y disponibilidad de modelos.
- **Protección:** HTTPS, TLS, CORS restringido, variables de entorno, permisos mínimos y eliminación de temporales.
- **Excepciones:** respuestas HTTP 400, 413, 415, 422, 429, 500 y 503 con mensajes controlados.
- **Despliegue:** Vercel: raíz frontend/, `npm run build`, salida dist/ y rutas SPA; Render: raíz backend/, `pip install -r requirements.txt`, inicio `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- **Configuración:** VITE_API_BASE_URL en frontend; DATABASE_URL, CORS_ORIGINS, APP_ENV y MODEL_PATH en backend. Verificar acceso a artefactos, /api/v1/health y proteger o deshabilitar /docs en producción.
- Aplicar la Ley 1581 de 2012 según corresponda y verificar el tratamiento de datos por los proveedores.

## 13. Riesgos técnicos

| Riesgo | Impacto | Medida de mitigación |
|---|---|---|
| Datasets insuficientes o sesgados | Alto | Evaluar calidad, autorización y representatividad. |
| Modelos con bajo rendimiento | Alto | Comparar algoritmos y validar métricas. |
| Interpretaciones médicas incorrectas | Alto | Referencias verificadas, revisión y advertencias. |
| Exposición de información sensible | Alto | Procesamiento temporal y controles de seguridad. |
| Fallos de BD o despliegue | Alto | Pruebas de conexión, respaldo y recuperación. |
| Dependencias incompatibles | Medio | Verificar y fijar versiones. |
| Recursos limitados en Render | Alto | Optimizar modelos y evaluar memoria y latencia. |

## 14. Control de versiones
**Repositorio:** Sanova en GitHub (`https://github.com/fauriorrego-create/SENOVA-SALUD.git`).
**Ramas:** main (estable), develop (integración), feature/*, fix/* y docs/*.
**Estrategia:** desarrollo colaborativo mediante Pull Requests, revisión y pruebas.
**Convenciones:** Conventional Commits; excluir credenciales, datasets no autorizados, binarios de modelos entrenados y datos médicos mediante `.gitignore`.

## 15. Criterios para iniciar la implementación
- [x] **Preparación técnica (T03–T06):** Constitución, especificación y plan aprobados; entornos unificados en Python `3.14.8` y Node `24.13.1`, arquitecturas y estrategias definidas.
- [x] **Base de datos (T07, T12–T14, T17):** Supabase PostgreSQL `17.12` migrado (`20261126_0001`, RLS activo), bucket privado `sanova-models` (`≤ 50 MB`), `4` tipos de radiografía, `74` referencias verificadas en 5 grupos poblacionales (`2026.2-multigrupo-nih-nhlbi-ada`) y metadatos/métricas diferenciadas (`pub_*` vs `own_*`) en `ai_models`/`model_metrics`.
- [x] **Integración funcional de los dos módulos (T08, T16, T18–T27):** radiografías operativas con `TorchXRayVision densenet121-res224-all` (`27.12 MB`, `SHA-256`, 4 hallazgos en `≥ 18` + visor clínico en pediatría/neonatología); laboratorio operativo en 5 grupos poblacionales por reglas deterministas + demo ML controlada (`18–80`, `lab_model_v1.0.0.joblib`).
- [ ] **Validación nube y cierre final (T29, T34, T37–T38):** pruebas locales (`55/55`) y QA visual en `360/768/1024/1440 px` completados; pendiente decisión de despliegue en Vercel/Render (limitación 512 MB RAM en Render Free documentada en `docs/DEMO_GUIDE.md`) y aprobación final del equipo.

## 16. Decisiones técnicas

| Decisión | Justificación | Fecha |
|---|---|---|
| Feature Architecture | Modularidad del frontend. | 26/11/2026 |
| Clean Architecture | Independencia de la lógica de negocio. | 26/11/2026 |
| FastAPI y Swagger UI | Servicios REST y documentación. | 26/11/2026 |
| PostgreSQL y Supabase | Persistencia e integridad con RLS y sin exposición pública. | 26/11/2026 |
| Pivote DL radiografías (preentrenado) | Se cancela entrenamiento propio en Colab/Kaggle; se integra `TorchXRayVision densenet121-res224-all` (Apache-2.0, `weights_only=True`, 4 hallazgos exactos); cuaderno Colab conservado solo como evidencia técnica. | 26/11/2026 |
| Laboratorio (reglas + demo ML) | Reglas deterministas verificadas (MedlinePlus/ADA/NCEP) como motor principal; `Logistic Regression` calibrada (`CDC NHANES 2021–2023`) solo como demostración académica controlada con salida continua sin bandas arbitrarias. | 26/11/2026 |
| Python 3.14.8 unificado | Sin dependencia de Google Colab; ejecución consistente en desarrollo local, FastAPI, PyTorch CPU y Scikit-learn. | 26/11/2026 |
| Binarios de modelos fuera de Git | Respaldo local seguro (`machine_learning/models/` gitignored) + bucket privado `sanova-models` (`≤ 50 MB`, RLS) verificados por `SHA-256`; manifiestos en `docs/models/`. | 26/11/2026 |
| Despliegue académico (Vercel/Render) | Ejecución local recomendada para las 2 presentaciones; factibilidad Vercel y restricción 512 MB RAM de Render Free documentadas en `docs/DEMO_GUIDE.md`. | 26/11/2026 |
| Cobertura de 5 grupos poblacionales y rediseño UI | Clasificación etaria en días/meses/años (`0–110`), `74` referencias NIH/ADA/NHLBI, bloqueo transparente de DL pediátrico/neonatal y ML `< 18`/`> 80`, más sistema visual salud-IA verificado en `360/768/1024/1440 px`. | 26/11/2026 |

## 17. Resultado esperado
Sanova deberá funcionar como un prototipo web modular del sector salud, con dos módulos de análisis médico, modelos evaluados, API REST documentada, PostgreSQL en Supabase, frontend en Vercel y backend en Render, cumpliendo los requisitos de calidad, seguridad, privacidad y responsabilidad médica.
