# TASKS.md — Sanova
**Etapa SDD:** 4. Ejecución.
**Proyecto:** Sanova | **Sector:** Salud
**Versión:** 1.0
**Responsable:** Equipo de desarrollo Sanova
**Fecha:** 26/11/2026
**Estado:** Pendiente

## 1. Objetivo
Organizar las actividades necesarias para desarrollar Sanova, un prototipo web que utiliza Machine Learning, Deep Learning y visión artificial para analizar radiografías (rayos X) y resultados de laboratorio.
Mantener coherencia con CONSTITUTION.md, PROJECT_SPEC.md v1.6 y PLAN.md v1.1, garantizando trazabilidad, calidad, seguridad y privacidad.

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
| | | | | | |

## 10. Registro de avance
Actualizar el estado, responsable y evidencia de cada tarea durante su ejecución.
| ID | Tarea | Responsable | Estado | Evidencia |
|---|---|---|---|---|
| T01 a T07 | Preparación | Por asignar | Pendiente | |
| T08 a T20 | Desarrollo de funcionalidades | Por asignar | Pendiente | |
| T21 a T27 | Interfaz e integración | Por asignar | Pendiente | |
| T28 a T35 | Pruebas | Por asignar | Pendiente | |
| T36 a T38 | Documentación y entrega | Por asignar | Pendiente | |
**Total:** 38 tareas distribuidas en cinco fases. Desglosar cada registro individualmente al iniciar su ejecución.

## 11. Checklist final del proyecto
- [ ] Todas las tareas obligatorias están completadas.
- [ ] Los dos módulos de Sanova funcionan correctamente.
- [ ] Se cumplen los requisitos funcionales y no funcionales vigentes.
- [ ] Se respetan Feature Architecture y Clean Architecture.
- [ ] Los datasets, modelos, referencias y métricas están aprobados.
- [ ] Las pruebas y criterios de aceptación están documentados.
- [ ] PostgreSQL en Supabase funciona correctamente.
- [ ] La API REST está documentada mediante Swagger UI.
- [ ] Se verificaron los controles de seguridad y privacidad.
- [ ] No existen errores críticos pendientes.
- [ ] El frontend y backend están desplegados en Vercel y Render.
- [ ] El repositorio y los documentos SDD están actualizados.
- [ ] La entrega final fue revisada y aprobada.

## 12. Resultado final
**Estado del proyecto:** [Pendiente / En progreso / Terminado]
**Funcionalidades completadas:** [Cantidad de 2]
**Tareas completadas:** [Cantidad de 38]
**Pruebas realizadas:** [Cantidad]
**Criterios de aceptación verificados:** [Cantidad]
**Errores pendientes:** [Cantidad]
**URL del frontend:** [Vercel]
**URL del backend:** [Render]
**Repositorio:** [GitHub]
**Observaciones:** [Resumen de resultados, limitaciones y pendientes]
