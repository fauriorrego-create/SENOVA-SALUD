# TASKS.md — Sanova
**Etapa SDD:** 4. Ejecución.
**Proyecto:** Sanova | **Sector:** Salud
**Versión:** 1.3
**Responsable:** Equipo de desarrollo Sanova
**Fecha:** 26/11/2026
**Estado:** Prototipo académico operativo (en validación final)

## 1. Objetivo
Organizar las actividades necesarias para desarrollar Sanova, un prototipo web que utiliza Machine Learning, Deep Learning y visión artificial para analizar radiografías (rayos X) y resultados de laboratorio.
Mantener coherencia con CONSTITUTION.md, PROJECT_SPEC.md v1.9 y PLAN.md v1.4, garantizando trazabilidad, calidad, seguridad y privacidad.

## 2. Reglas de ejecución
1. Consultar los documentos SDD antes de iniciar cada tarea.
2. Ejecutar las tareas individualmente, respetando su orden y dependencias.
3. Implementar únicamente las dos funcionalidades establecidas.
4. Respetar las tecnologías, arquitecturas y convenciones aprobadas.
5. Solicitar autorización antes de modificar requisitos, modelos o esquemas.
6. Revisar los cambios generados por inteligencia artificial.
7. Ejecutar las pruebas correspondientes y registrar evidencias.
8. Documentar errores, bloqueos, decisiones y archivos modificados.
9. No almacenar información médica individual ni generar resultados ficticios.
10. Marcar una tarea como completada únicamente después de verificar su cumplimiento.
**Formato de tareas:** ID, objetivo, actividades, requisitos, archivos, dependencias, criterio de finalización y evidencia.
**Responsable:** equipo de desarrollo Sanova; asignación individual pendiente.
**Estado inicial:** Pendiente para todas las tareas. Registrar cambios en el apartado 10.

## 3. Estados de las tareas
- **Pendiente:** actividad sin iniciar.
- **En progreso:** actividad en desarrollo.
- **Bloqueada:** existe una dependencia o impedimento.
- **En revisión:** requiere verificación y aprobación.
- **Completada:** cumple los criterios y cuenta con evidencias verificables.

## 4. Fase 1. Preparación del proyecto
**Objetivo:** establecer la documentación, repositorio, entornos, arquitecturas y conexión inicial a la base de datos.
| ID | Objetivo y actividades | Requisitos | Archivos o recursos | Dependencia | Criterio de finalización y evidencia |
|---|---|---|---|---|---|
| T01 | Revisar y aprobar los cuatro documentos SDD; resolver contradicciones. | RNF-018 | docs/ | Ninguna | Documentos coherentes y aprobados. Evidencia: revisión registrada. |
| T02 | Crear repositorio GitHub, ramas main y develop, README.md y .gitignore. | RNF-008/018 | .git/, README.md, .gitignore | T01 | Repositorio operativo. Evidencia: ramas y commit inicial. |
| T03 | Verificar versiones de Python, Node.js, npm y dependencias compatibles. | RNF-008/013 | requirements.txt, package.json | T02 | Versiones definidas. Evidencia: registro de compatibilidad. |
| T04 | Configurar React, TypeScript, Vite, Material UI y Feature Architecture. | RNF-008/009 | frontend/ | T03 | Frontend ejecutable. Evidencia: compilación y estructura. |
| T05 | Configurar Python, venv, FastAPI, Uvicorn y Clean Architecture. | RF-029/034, RNF-008/009/014 | backend/ | T03 | API inicial operativa. Evidencia: /health y Swagger UI. |
| T06 | Configurar entorno de ML, DL, visión artificial y Jupyter Notebook. | RNF-012/013 | machine_learning/ | T03 | Bibliotecas compatibles. Evidencia: pruebas de importación. |
| T07 | Crear proyecto Supabase, configurar PostgreSQL y variables de entorno. | RF-037, RNF-019 | backend/app/infrastructure/database/ | T05 | Conexión segura verificada. Evidencia: prueba de conexión. |
**Entregable:** repositorio, documentación, entornos, arquitecturas y conexión inicial operativos.

## 5. Fase 2. Desarrollo de funcionalidades
**Objetivo:** implementar la persistencia, preparar los modelos de inteligencia artificial y desarrollar los servicios de análisis.
| ID | Objetivo y actividades | Requisitos | Archivos o recursos | Dependencia | Criterio de finalización y evidencia |
|---|---|---|---|---|---|
| T08 | Definir tipos de radiografías, hallazgos, pruebas de laboratorio, parámetros y unidades admitidas. | RF-011/012/023/024, RNF-012 | docs/ | T01 | Alcance clínico delimitado y aprobado. Evidencia: catálogo definido. |
| T09 | Seleccionar datasets autorizados, anonimizados y representativos; verificar licencias y calidad. | RNF-004/012/013 | machine_learning/datasets/ | T06, T08 | Datasets aprobados. Evidencia: fuentes, licencias y descripción. |
| T10 | Limpiar, transformar y dividir datos en entrenamiento, validación y prueba sin fugas. | RF-014, RNF-012/013 | machine_learning/datasets/, notebooks/ | T09 | Datos preparados. Evidencia: scripts y distribución de conjuntos. |
| T11 | Definir algoritmos candidatos, métricas, umbrales y condiciones de aceptación. | RNF-001/002/012/013/015 | docs/models/, docs/testing/ | T08, T09 | Criterios aprobados antes del entrenamiento. Evidencia: protocolo de evaluación. |
| T12 | Diseñar las nueve tablas propuestas, relaciones, claves y restricciones. | RF-035/036/037, RNF-019 | backend/app/infrastructure/database/ | T07, T08 | Esquema aprobado. Evidencia: modelo relacional. |
| T13 | Implementar SQLAlchemy, Psycopg, repositorios y migraciones Alembic. | RF-035/036/037, RNF-019 | backend/migrations/, infrastructure/ | T12 | Migraciones ejecutadas correctamente. Evidencia: esquema en Supabase. |
| T14 | Registrar catálogos, parámetros e intervalos de referencia verificados y contextualizados. | RF-023/026/035, RNF-011/019 | backend/, migrations/ | T13 | Referencias disponibles y trazables. Evidencia: consultas PostgreSQL. |
| T15 | Entrenar y evaluar el modelo radiográfico; implementar preprocesamiento con OpenCV y Pillow e inferencia con PyTorch. | RF-011 a RF-016, RNF-012/013 | machine_learning/training/, evaluation/ | T10, T11 | Modelo evaluado según criterios aprobados. Evidencia: métricas y resultados. |
| T16 | Implementar análisis de laboratorio mediante reglas verificadas y ML cuando esté justificado y aprobado. | RF-023 a RF-028, RNF-012/013 | machine_learning/training/, backend/ | T10, T11, T14 | Interpretaciones verificadas. Evidencia: pruebas y métricas aplicables. |
| T17 | Exportar, versionar y verificar artefactos, parámetros, métricas y hash SHA-256. | RF-030/036, RNF-012/013 | machine_learning/models/, docs/models/ | T15, T16 | Artefactos reproducibles. Evidencia: versiones y registros técnicos. |
| T18 | Implementar entidades, interfaces, casos de uso, DTO y excepciones del dominio. | RF-011 a RF-016, RF-023 a RF-028, RNF-008/009 | backend/app/domain/, application/ | T08, T12 | Lógica independiente de frameworks. Evidencia: pruebas unitarias. |
| T19 | Integrar modelos, preprocesamiento, referencias, repositorios y eliminación de temporales. | RF-014/015/026/027/030/032/035/036 | backend/app/infrastructure/ | T14, T17, T18 | Servicios integrados. Evidencia: pruebas de inferencia y persistencia. |
| T20 | Implementar endpoints REST, esquemas Pydantic, validaciones, errores y documentación OpenAPI. | RF-011 a RF-016, RF-023 a RF-037, RNF-003/014 | backend/app/presentation/ | T19 | API funcional. Evidencia: pruebas de endpoints mediante Swagger UI. |
**Entregable:** base de datos, modelos evaluados, reglas de análisis y API REST funcionales.

## 6. Fase 3. Interfaz e integración
**Objetivo:** desarrollar la interfaz web e integrar los dos módulos con los servicios del backend.
| ID | Objetivo y actividades | Requisitos | Archivos o recursos | Dependencia | Criterio de finalización y evidencia |
|---|---|---|---|---|---|
| T21 | Definir identidad visual, componentes reutilizables y diseño responsive accesible. | RNF-005/006/007 | frontend/src/shared/, assets/ | T04 | Diseño coherente. Evidencia: componentes visuales. |
| T22 | Implementar página principal, navegación y rutas de los dos módulos. | RF-001/002 | frontend/src/app/, features/home/ | T21 | Navegación funcional. Evidencia: CP-001. |
| T23 | Crear interfaz radiográfica con selector, carga, validación, vista previa y resultados. | RF-003, RF-011 a RF-016 | frontend/src/features/xray-analysis/ | T20, T22 | Flujo radiográfico completo. Evidencia: CP-006/007. |
| T24 | Crear interfaz de laboratorio con selector, valores, unidades, validaciones y resultados. | RF-003, RF-023 a RF-028 | frontend/src/features/lab-analysis/ | T20, T22 | Flujo de laboratorio completo. Evidencia: CP-010/011. |
| T25 | Configurar Axios, servicios REST y comunicación con FastAPI. | RF-029/030/031/035/037, RNF-014 | frontend/src/shared/ | T20, T23, T24 | Solicitudes y respuestas correctas. Evidencia: pruebas de integración. |
| T26 | Implementar estados inicial, carga, éxito, error y reinicio de análisis. | RF-003/004/005/031, RNF-005 | frontend/src/features/ | T25 | Estados y validaciones correctos. Evidencia: CP-002/003/014. |
| T27 | Incorporar advertencias médicas, limitaciones y limpieza de datos temporales en frontend. | RF-005/032/033, RNF-004/017 | frontend/src/features/, shared/ | T26 | Privacidad y advertencias verificadas. Evidencia: CP-015/019. |
**Entregable:** aplicación web integrada con los dos módulos de análisis.

## 7. Fase 4. Pruebas
**Objetivo:** comprobar los requisitos, criterios de aceptación, calidad de modelos y funcionamiento integral.
| ID | Objetivo y actividades | Requisitos | Archivos o recursos | Dependencia | Criterio de finalización y evidencia |
|---|---|---|---|---|---|
| T28 | Ejecutar pruebas unitarias, funcionales, integración y contratos API con Pytest y Vitest. | RF vigentes, RNF-014/015 | frontend/tests/, backend/tests/ | T27 | Pruebas obligatorias ejecutadas. Evidencia: reportes y CP aplicables. |
| T29 | Evaluar modelos con datos independientes; verificar sensibilidad, especificidad, F1 y AUROC cuando correspondan, sesgos y limitaciones. | RNF-012/013 | machine_learning/evaluation/ | T17, T28 | Métricas dentro de umbrales aprobados. Evidencia: CP-018. |
| T30 | Probar integridad, migraciones, consultas, respaldo y recuperación de PostgreSQL. | RF-035/036/037, RNF-019 | backend/tests/ | T13, T28 | Persistencia y recuperación verificadas. Evidencia: CP-025/026. |
| T31 | Verificar seguridad, archivos maliciosos, credenciales, CORS y ausencia de datos médicos persistentes. | RF-032/033, RNF-003/004/017/020 | frontend/tests/, backend/tests/ | T28 | Controles de seguridad verificados. Evidencia: CP-015/019/021. |
| T32 | Ejecutar pruebas de rendimiento, concurrencia, memoria, fallos y recuperación. | RNF-001/002/010/011/016 | backend/tests/ | T28 | Indicadores dentro de límites aprobados. Evidencia: CP-017/023. |
| T33 | Verificar usabilidad, accesibilidad, compatibilidad y cumplimiento de arquitecturas. | RNF-005/006/007/008/009 | frontend/tests/, backend/tests/ | T28 | Diseño y arquitectura conformes. Evidencia: CP-020/022. |
| T34 | Realizar despliegue de prueba en Vercel y Render; verificar Supabase, modelos, HTTPS y variables de entorno. | RF-029/030/037, RNF-019/020 | Vercel, Render, Supabase | T29 a T33 | Servicios conectados y operativos. Evidencia: CP-027. |
| T35 | Registrar defectos, corregir errores prioritarios, repetir pruebas y verificar criterios de aceptación. | RNF-015/018, CA vigentes | docs/testing/, código afectado | T28 a T34 | Sin defectos críticos pendientes. Evidencia: matriz de pruebas y correcciones. |
**Entregable:** sistema validado, resultados de pruebas, métricas y evidencias documentadas.

## 8. Fase 5. Documentación y entrega
**Objetivo:** documentar, desplegar y entregar el prototipo funcional.
| ID | Objetivo y actividades | Requisitos | Archivos o recursos | Dependencia | Criterio de finalización y evidencia |
|---|---|---|---|---|---|
| T36 | Actualizar README.md, instalación, ejecución, arquitectura, API, base de datos, modelos, datasets y limitaciones. | RF-034, RNF-013/014/018 | README.md, docs/ | T35 | Documentación completa. Evidencia: archivos versionados. |
| T37 | Ejecutar despliegue final: frontend en Vercel, backend en Render y PostgreSQL en Supabase; verificar servicios y modelos. | RF-029/030/037, RNF-019/020 | Vercel, Render, Supabase | T36 | Aplicación publicada y operativa. Evidencia: URLs y pruebas finales. |
| T38 | Revisar requisitos, restricciones, criterios de aceptación, repositorio, documentación y demostración final. | RF/RNF/CA vigentes | docs/, README.md, GitHub | T37 | Entrega revisada y aprobada. Evidencia: acta y demostración. |
**Entregable:** Sanova desplegado, documentado, evaluado y aprobado.

## 9. Registro de errores
Registrar los defectos reales detectados durante la implementación, sin inventar incidencias.
| ID | Error | Tarea relacionada | Prioridad | Estado | Evidencia |
|---|---|---|---|---|---|
| ERR-001 | Incompatibilidad de props de estilo directas (`fontWeight`, `maxWidth`, `alignItems`, `mb`) en `Typography` y `Stack` bajo `@mui/material@9.6.0` (`TS2769`). | T04 | Media | Resuelto | Migración de estilos al prop `sx` en `HomePage.tsx`, `XrayAnalysisPage.tsx`, `LabAnalysisPage.tsx` y `AppLayout.tsx`; `tsc -b && vite build` exitoso (753 ms) y Vitest `3/3` aprobadas. |
| ERR-002 | Props deprecadas en `@mui/material@9.6.0` (`containedPrimary`, `inputProps`, `PaperProps`) y carpeta duplicada `frontend/src/tests/`. | T21–T24 | Media | Resuelto | Actualización a selectores `contained` en `theme.ts`, `slotProps` en `TextField`/`Drawer` y restauración de `frontend/tests/setup.ts`; `tsc -b && vite build` exitoso y Vitest `9/9` aprobadas. |
| ERR-003 | Especificidad CSS en `theme.ts` provocaba que botones `contained` deshabilitados conservaran fondo azul primario con texto gris de bajo contraste; además `session_scope()` descartaba el pool SQLAlchemy por solicitud. | T21, T07 | Media | Resuelto | Añadido override `&.Mui-disabled` con contraste WCAG AA (`#475569` sobre `#E2E8F0`) en `theme.ts` y pool SQLAlchemy compartido con consulta única de salud en `session.py`/`model_status_checker.py` (Pytest `27/27` en `17.94 s`). |
| ERR-004 | En emulación móvil real `360 px`, `Stack spacing={1}` junto a `flexWrap: 'wrap'` desplazaba 8 px la segunda fila de chips en los encabezados de Radiografías y Laboratorio, y `LabAnalysisPage` mostraba brevemente estado pendiente antes de resolver la carga inicial del catálogo. | T21, T24 | Baja | Resuelto | Eliminado `spacing={1}` redundante en `XrayAnalysisPage.tsx` y `LabAnalysisPage.tsx`, y añadido esqueleto `LoadingState` durante la consulta inicial del catálogo (`Vitest 10/10`, `vite build 773 ms`, `overflowPx: 0` en `360 px`). |
| ERR-005 | `PostgresHealthChecker.check()` descartaba mediante `engine.dispose()` el pool SQLAlchemy compartido en cada consulta `GET /api/v1/health`, causando latencia innecesaria y fallos intermitentes bajo consultas concurrentes de navegación; además `lab_inference_adapter.py` importaba `pydantic_settings` en el nivel superior, rompiendo pruebas en el entorno aislado `machine_learning/.venv`. | T19, T30 | Alta | Resuelto | Se reutilizó el pool compartido sin `dispose()` en `status_checker.py`, se optimizó `sha256_verifier.py` y `_check_xray_runtime_deps()` con `importlib.util.find_spec`, y se difirió la importación de `model_registry` en `lab_inference_adapter.py` (`52/52` pruebas aprobadas y QA visual E2E en verde). |

## 10. Registro de avance
Actualizar el estado, responsable y evidencia de cada tarea durante su ejecución.
| ID | Tarea | Responsable | Estado | Evidencia |
|---|---|---|---|---|
| T01 | Revisar y aprobar los cuatro documentos SDD; resolver contradicciones | Equipo Sanova / Agente IA | Completada | Documentos coherentes y actualizados dentro de límites: `CONSTITUTION.md` (`145` líneas), `PROJECT_SPEC.md` v1.9 (`296` líneas), `PLAN.md` v1.4 (`195` líneas) y `TASKS.md` v1.3. |
| T02 | Crear repositorio GitHub, ramas main y develop, README.md y .gitignore | Equipo Sanova / Agente IA | Completada | Remoto `origin` (`SENOVA-SALUD.git`), ramas `main` y `develop`, commit inicial `cb3aea1`, `README.md` y `.gitignore` excluyendo `.env`, `.pt` y `.joblib` verificados. |
| T03 | Verificar versiones de Python, Node.js, npm y dependencias compatibles | Agente IA | Completada | Python `3.14.8` unificado en `backend/.venv` (con `requirements-inference.txt`) y `machine_learning/.venv`; Node.js `24.13.1` / npm `11.10.0`. |
| T04 | Configurar React, TypeScript, Vite, Material UI y Feature Architecture | Agente IA | Completada | Estructura Feature Architecture operativa en `frontend/`; compilación estricta (`vite build 707 ms`) y Vitest (`14/14`) verificados. |
| T05 | Configurar Python, venv, FastAPI, Uvicorn y Clean Architecture | Agente IA | Completada | Capas Clean Architecture verificadas por AST (`backend/app/`); `/api/v1/health`, Swagger UI y `29/29` Pytest aprobadas. |
| T06 | Configurar entorno de ML, DL, visión artificial y Jupyter Notebook | Agente IA | Completada | Entorno CPU operativo en `machine_learning/.venv`; `12/12` Pytest ML aprobadas. |
| T07 | Crear proyecto Supabase, configurar PostgreSQL y variables de entorno | Equipo Sanova / Agente IA | Completada | Conexión TLS real a Supabase PostgreSQL `17.12` verificada mediante `SELECT 1`, pool compartido y `GET /api/v1/health`. |
| T08 | Definir tipos de radiografías, hallazgos, pruebas de laboratorio, parámetros y unidades admitidas | Equipo Sanova / Agente IA | Completada | Cobertura de 5 grupos poblacionales (recién nacidos, niños, adolescentes, adultos y adultos mayores): `4` tipos RX (PA/AP adultos con DL + pediátrico/neonatal solo visor clínico) + Hemograma (5 parámetros) + Perfil metabólico/renal/lipídico (4 parámetros). |
| T09 | Seleccionar datasets autorizados, anonimizados y representativos; verificar licencias y calidad | Equipo Sanova / Agente IA | Completada | Modelo preentrenado `TorchXRayVision densenet121-res224-all` (Apache-2.0) y muestras públicas NIH CC0 verificados; `CDC NHANES 2021–2023` (7 archivos `.xpt`, `SHA-256`) documentado. |
| T10 | Limpiar, transformar y dividir datos en entrenamiento, validación y prueba sin fugas | Equipo Sanova / Agente IA | En progreso | `CDC NHANES 2021–2023` preparado sin fuga (`2 944` registros, `1 766/589/589`). Preparación masiva de NIH ChestX-ray14 cancelada por pivote a modelo preentrenado (no marcada como ejecutada). |
| T11 | Definir algoritmos candidatos, métricas, umbrales y condiciones de aceptación | Equipo Sanova / Agente IA | Completada | Protocolos y diagnósticos documentados en `docs/models/` para ambos módulos (métricas publicadas de terceros para DL y comparativa de 3 algoritmos + bootstrap IC 95 % para laboratorio). |
| T12 | Diseñar las nueve tablas propuestas, relaciones, claves y restricciones | Equipo Sanova / Agente IA | Completada | Esquema de las 9 tablas aprobado con PK, FK, UNIQUE, CHECK, índices, `supported_finding_codes`, `methodology_note` y RLS. |
| T13 | Implementar SQLAlchemy, Psycopg, repositorios y migraciones Alembic | Agente IA | Completada | `alembic upgrade head` (`20261126_0001`) ejecutado en Supabase; 9 tablas + `alembic_version` con RLS 100 % activo y `0` permisos públicos. |
| T14 | Registrar catálogos, parámetros e intervalos de referencia verificados y contextualizados | Agente IA | Completada | `seed_catalogs.py` verificado en Supabase: `2` módulos, `4` tipos RX (`chest_pa`, `chest_ap`, `chest_pediatric`, `chest_neonatal`), `8` hallazgos, `2` pruebas, `9` parámetros y `74` intervalos verificados en 5 grupos poblacionales (`2026.2-multigrupo-nih-nhlbi-ada`). |
| T15 | Entrenar y evaluar el modelo radiográfico; preprocesamiento OpenCV/Pillow e inferencia PyTorch | Equipo Sanova / Agente IA | En revisión | **Pivote de estrategia:** entrenamiento propio en Colab/Kaggle cancelado (cuaderno conservado solo como evidencia técnica, NO marcado como ejecutado). Preprocesamiento OpenCV/Pillow e inferencia real PyTorch integrados con `TorchXRayVision densenet121-res224-all` (Apache-2.0, `weights_only=True`, `6 966 034` parámetros). |
| T16 | Implementar análisis de laboratorio mediante reglas verificadas y ML cuando esté aprobado | Agente IA | Completada | Motor determinista operativo como flujo principal contra Supabase + `Logistic Regression` calibrada (`NHANES 2021–2023`) habilitada exclusivamente como demostración académica controlada (salida continua sin bandas arbitrarias ni clasificación binaria). |
| T17 | Exportar, versionar y verificar artefactos, parámetros, métricas y hash SHA-256 | Agente IA | Completada | `xray_model_v1.0.0.pt` (`27.12 MB`, `weights_only=True`) y `lab_model_v1.0.0.joblib` (`3 780 B`) verificados (`≤ 50 MB`, compatibles con `sanova-models`), registrados con `SHA-256` y métricas diferenciadas (`pub_*` vs `own_*`) en Supabase `ai_models`/`model_metrics` vía `seed_models.py`. |
| T18 | Implementar entidades, interfaces, casos de uso, DTO y excepciones del dominio | Agente IA | Completada | Capa de dominio y casos de uso (incluyendo `LabMLInferenceService`) verificados por pruebas unitarias y validación AST sin dependencias de frameworks. |
| T19 | Integrar modelos, preprocesamiento, referencias, repositorios y eliminación de temporales | Agente IA | Completada | `SafeXrayInferenceAdapter` (PyTorch CPU + OpenCV en memoria + `SHA-256` + `weights_only=True`), `SafeLabMLInferenceAdapter` (demo controlada + bloqueo `> 80`), `PillowXrayImageProcessor` y repositorios PostgreSQL integrados y verificados. |
| T20 | Implementar endpoints REST, esquemas Pydantic, validaciones, errores y documentación OpenAPI | Agente IA | Completada | Los 6 endpoints de `/api/v1` operativos en vivo (`200 OK`) contra Supabase con inferencia real en `/xray/analyze` y `/lab-results/analyze`, `/health` diferenciado (`status: operational`) y OpenAPI/Swagger UI. |
| T21 | Definir identidad visual, componentes reutilizables y diseño responsive accesible | Agente IA | Completada | Rediseño integral salud-IA (`#2563EB`, `#10B981`, `#0D9488`, `#38BDF8`, `#0F2742`, `#D1FAE5`, `#FFFFFF`, `#F1F5F9`), marca vectorial propia, animaciones respetando `prefers-reduced-motion` y verificación en `360/768/1024/1440 px` (`overflowPx: 0`, `imgsWithoutAlt: 0`, contraste WCAG AA). |
| T22 | Implementar página principal, navegación y rutas de los dos módulos | Agente IA | Completada | Landing rediseñada de 7 secciones con visual clínico interactivo y cobertura poblacional, navbar glassmorphic con popover de 5 subsistemas y rutas `/`, `/xray-analysis` y `/lab-analysis` verificadas en Vitest (`CP-001`) y navegador real. |
| T23 | Crear interfaz radiográfica con selector, carga, validación, vista previa y resultados | Agente IA | Completada | Flujo E2E con edad en días/meses/años y detección automática de grupo: `TorchXRayVision DenseNet-121` en adultos/adultos mayores con gráfico comparativo de barras y 4 tarjetas no calibradas; modo solo visor clínico sin extrapolación en población pediátrica y neonatal (`XrayAnalysis.test.tsx 4/4`). |
| T24 | Crear interfaz de laboratorio con selector, valores, unidades, validaciones y resultados | Agente IA | Completada | Edad en días/meses/años, auto-detección de 5 grupos poblacionales, transparencia explícita `"Sin rango verificado"`, tarjetas KPI, medidores visuales y panel por pestañas separando demo ML NHANES (`18–80`) de 5 casos deterministas por grupo etario (`LabAnalysis.test.tsx 6/6`). |
| T25 | Configurar Axios, servicios REST y comunicación con FastAPI | Agente IA | Completada | Servicios tipados Axios ↔ Pydantic en camelCase verificados en vivo entre React (`5173`) y FastAPI (`8000`) con manejo controlado de errores. |
| T26 | Implementar estados inicial, carga, éxito, error y reinicio de análisis | Agente IA | Completada | Estados inicial, esqueleto de carga, procesamiento, éxito, error controlado y reinicio verificados en ambos módulos (`CP-002`/`CP-003`/`CP-014`). |
| T27 | Incorporar advertencias médicas, limitaciones y limpieza de datos temporales en frontend | Agente IA | Completada | Avisos médicos y limitaciones en cada resultado, revocación de `ObjectURL` verificada y `localStorage`/`sessionStorage` vacíos comprobados en navegador (`CP-015`/`CP-019`). |
| T28 | Ejecutar pruebas unitarias, funcionales, integración y contratos API con Pytest y Vitest | Agente IA | Completada | `55 / 55` pruebas automatizadas aprobadas (`29` Pytest backend con Supabase real y pruebas multigrupo, `12` Pytest ML, `14` Vitest frontend) + `tsc -b && vite build` (`707 ms`). |
| T29 | Evaluar modelos con datos independientes; métricas, sesgos y limitaciones | Equipo Sanova / Agente IA | En progreso | Evaluación propia completa para laboratorio ML (`NHANES 2021–2023`: AUROC `0.7500`, 5×5 CV, bootstrap IC 95 %, sesgo etario y estatinas). Radiografías documentadas con benchmarks publicados de terceros (`TorchXRayVision`), sin evaluación clínica propia en Colombia. |
| T30 | Probar integridad, migraciones, consultas, respaldo y recuperación de PostgreSQL | Agente IA | Completada | 9 tablas, RLS, bucket `sanova-models`, `ai_models`, `model_metrics`, `technical_events` y pool SQLAlchemy verificados en `test_supabase_persistence.py` (`CP-025`). |
| T31 | Verificar seguridad, archivos maliciosos, credenciales, CORS y ausencia de datos médicos persistentes | Agente IA | Completada | Rechazo de PDF/archivos corruptos (`415`/`422`), `SHA-256` obligatorio, `weights_only=True`, `.gitignore` verificado y cero datos médicos en BD o navegador (`CP-019`/`CP-021`). |
| T32 | Ejecutar pruebas de rendimiento, concurrencia, memoria, fallos y recuperación | Agente IA | Completada | Latencias reales verificadas en caliente (radiografía `2.55 s ≤ 15 s`, laboratorio reglas `1.42 s ≤ 3 s`, demo ML `2.35 s ≤ 3 s`) y RAM real de Uvicorn medida (`566.76 MB` con ambos modelos; restricción Render Free `512 MB` documentada). |
| T33 | Verificar usabilidad, accesibilidad, compatibilidad y cumplimiento de arquitecturas | Agente IA | Completada | Verificación visual real en `360×800`, `768×1024`, `1024×768` y `1440×900` en las 3 rutas (`overflowPx: 0`, `imgsWithoutAlt: 0`, `0` errores de consola) y validación AST de Clean Architecture (`CP-020`/`CP-022`). |
| T34 | Realizar despliegue de prueba en Vercel y Render; verificar Supabase, modelos, HTTPS y variables | Equipo Sanova | Pendiente | Pendiente autorización/plan del equipo; factibilidad Vercel y restricción `512 MB` RAM de Render Free documentadas en `docs/DEMO_GUIDE.md`. |
| T35 | Registrar defectos, corregir errores prioritarios, repetir pruebas y verificar criterios de aceptación | Agente IA | En revisión | `ERR-001` a `ERR-005` registrados y resueltos con `0` defectos críticos locales; cierre definitivo condicionado a `T34`. |
| T36 | Actualizar README.md, instalación, ejecución, arquitectura, API, BD, modelos y limitaciones | Agente IA | Completada | `README.md`, los 4 documentos SDD, manifiestos `docs/models/` y guía `docs/DEMO_GUIDE.md` actualizados y consistentes. |
| T37 | Ejecutar despliegue final: frontend en Vercel, backend en Render y PostgreSQL en Supabase | Equipo Sanova | Pendiente | Pendiente decisión del equipo tras las 2 demostraciones académicas (ejecución local + Supabase operativa). |
| T38 | Revisar requisitos, restricciones, criterios de aceptación, repositorio, documentación y demostración final | Equipo Sanova | Pendiente | Pendiente revisión humana y presentaciones académicas finales. |
**Total:** 38 tareas distribuidas en cinco fases (`31` completadas, `2` en progreso, `2` en revisión, `3` pendientes).

## 11. Checklist final del proyecto
- [ ] Todas las tareas obligatorias están completadas (`31 / 38`; pendientes nube `T34`/`T37`, cierre `T35`/`T38` y entrenamiento propio cancelado `T10`/`T15`/`T29`).
- [x] Los dos módulos de Sanova funcionan correctamente de extremo a extremo.
- [x] Se cumplen los requisitos funcionales y no funcionales verificables en entorno local + Supabase.
- [x] Se respetan Feature Architecture y Clean Architecture.
- [ ] Los datasets, modelos, referencias y métricas están aprobados definitivamente (prototipo académico con modelo preentrenado y demo ML controlada).
- [x] Las pruebas y criterios de aceptación verificados están documentados.
- [x] PostgreSQL en Supabase funciona correctamente con RLS y catálogos/modelos registrados.
- [x] La API REST está documentada mediante Swagger UI.
- [x] Se verificaron los controles de seguridad y privacidad.
- [x] No existen errores críticos pendientes.
- [ ] El frontend y backend están desplegados en Vercel y Render (ejecución local recomendada para demostraciones; ver `docs/DEMO_GUIDE.md`).
- [x] El repositorio local y los documentos SDD están actualizados (sin `git commit`/`push` automático).
- [ ] La entrega final fue revisada y aprobada por el equipo.

## 12. Resultado final
**Estado del proyecto:** Prototipo académico operativo (local + Supabase PostgreSQL TLS)
**Funcionalidades completadas:** 2 de 2 con cobertura de 5 grupos poblacionales (análisis de radiografías operativo de extremo a extremo con `TorchXRayVision densenet121-res224-all` preentrenado Apache-2.0 en adultos y adultos mayores `≥ 18` sobre 4 hallazgos exactos + modo solo visor clínico para pediatría y neonatología; análisis de laboratorio operativo con `74` intervalos deterministas verificados en 5 grupos etarios + demostración académica controlada de `Logistic Regression` calibrada en `CDC NHANES 2021–2023` acotada a `18–80` años)
**Tareas completadas:** 31 de 38 (`T01` a `T09`, `T11` a `T14`, `T16` a `T28`, `T30` a `T33` y `T36`; no completadas/adaptadas: `T10`, `T15`, `T29`, `T34`, `T35`, `T37` y `T38`)
**Pruebas realizadas:** 55 automatizadas aprobadas (`29` Pytest backend con integración real a Supabase, cobertura poblacional e inferencia E2E de ambos modelos, `12` Pytest ML y `14` Vitest frontend) + `tsc -b && vite build` (`707 ms`) + benchmark real de latencia y RAM de Uvicorn (`566.76 MB` con ambos modelos) + QA visual E2E en `360 px`, `768 px`, `1024 px` y `1440 px` vía CDP (`0 px` overflow, `0` errores de consola)
**Criterios de aceptación verificados:** 16 de 19 verificados en local + Supabase (`CA-001` a `CA-003`, `CA-005`, `CA-007` a `CA-012`, `CA-014` a `CA-020`; pendientes/parciales: `CA-013` evaluación clínica propia en radiografías y `CA-021` despliegue nube Vercel/Render)
**Errores pendientes:** 0
**URL del frontend:** Local: `http://127.0.0.1:5173/` (Vercel pendiente decisión del equipo)
**URL del backend:** Local: `http://127.0.0.1:8000` (Render pendiente; restricción `512 MB` RAM de Render Free documentada en `docs/DEMO_GUIDE.md`)
**Repositorio:** https://github.com/fauriorrego-create/SENOVA-SALUD.git
**Observaciones:** Se canceló el entrenamiento propio en Google Colab/Kaggle; el cuaderno y scripts previos se conservan solo como evidencia técnica reutilizable. Todo el sistema opera unificado en Python `3.14.8` con ambos módulos integrados de principio a fin y listos para las dos presentaciones académicas (ver `docs/DEMO_GUIDE.md`).

