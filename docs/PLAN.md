# PLAN.md — Sanova
**Etapa SDD:** 3. Planificación.
**Proyecto:** Sanova | **Sector:** Salud
**Versión:** 1.1
**Responsable:** Equipo de desarrollo Sanova
**Fecha:** 26/11/2026
**Estado:** En revisión

## 1. Objetivo del plan
Establecer la estrategia técnica para desarrollar Sanova mediante Machine Learning, Deep Learning y visión artificial, respetando los requisitos y restricciones aprobados.
**Resultado técnico esperado:** aplicación web para analizar radiografías y resultados de laboratorio, proporcionando información orientativa sin sustituir el diagnóstico médico.

## 2. Documentos de referencia
- CONSTITUTION.md: principios, tecnologías y restricciones.
- PROJECT_SPEC.md: requisitos, alcance y criterios de aceptación.
- Decisiones técnicas aprobadas durante la clarificación.
**Versión de la especificación utilizada:** 1.6.

## 3. Tecnologías y dependencias

| Tecnología | Propósito | Versión |
|---|---|---|
| React, TypeScript, Vite y Material UI | Frontend web. | Por definir |
| Python, FastAPI y Uvicorn | Backend y API REST. | Por definir |
| Axios, Swagger UI y OpenAPI | Comunicación y documentación. | Por verificar |
| Scikit-learn y Joblib | Machine Learning para laboratorio, según método aprobado. | Por definir |
| PyTorch y Torchvision | Deep Learning para radiografías. | Por definir |
| OpenCV y Pillow | Procesamiento de imágenes. | Por definir |
| NumPy y Pandas | Procesamiento de datos. | Por definir |
| Pydantic y Python Multipart | Validación de solicitudes. | Por definir |
| PostgreSQL y Supabase | Base de datos. | Por verificar |
| SQLAlchemy, Psycopg y Alembic | Persistencia y migraciones. | Por definir |
| Pytest y Vitest | Pruebas automatizadas. | Por definir |
| Git, GitHub, VS Code y Antigravity | Desarrollo y control de versiones. | Por verificar |
| Vercel y Render | Despliegue. | Por verificar |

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
**Candidatos por evaluar:** CNN (ResNet o DenseNet) para radiografías; reglas verificadas y, si procede, Random Forest para laboratorio. No se consideran aprobados.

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
**Relaciones:** modules 1:N ai_models y technical_events; lab_tests 1:N lab_parameters; lab_parameters 1:N reference_ranges; ai_models 1:N model_metrics.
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
**Repositorio:** Sanova en GitHub; URL pendiente de asignación.
**Ramas:** main (estable), develop (integración), feature/*, fix/* y docs/*.
**Estrategia:** desarrollo colaborativo mediante Pull Requests, revisión y pruebas.
**Convenciones:** Conventional Commits; excluir credenciales, datasets no autorizados y datos médicos mediante .gitignore.

## 15. Criterios para iniciar la implementación
- [ ] Constitución y especificación aprobadas.
- [ ] Requisitos claros y restricciones revisadas.
- [ ] Ambigüedades importantes resueltas.
- [ ] Arquitectura definida.
- [ ] Tecnologías y versiones seleccionadas.
- [ ] Responsabilidades de los dos módulos establecidas.
- [ ] Datasets, algoritmos, referencias y métricas aprobados.
- [ ] Estrategia de pruebas, seguridad y despliegue definida.
- [ ] Plan revisado y aprobado por el equipo.

## 16. Decisiones técnicas

| Decisión | Justificación | Fecha |
|---|---|---|
| Feature Architecture | Modularidad del frontend. | 26/11/2026 |
| Clean Architecture | Independencia de la lógica de negocio. | 26/11/2026 |
| FastAPI y Swagger UI | Servicios REST y documentación. | 26/11/2026 |
| PostgreSQL y Supabase | Persistencia e integridad de datos. | 26/11/2026 |
| PyTorch y visión artificial | Análisis radiográfico. | 26/11/2026 |
| Reglas verificadas y ML cuando aplique | Análisis de laboratorio. | 26/11/2026 |
| Vercel y Render | Despliegue independiente. | 26/11/2026 |
| Datasets, algoritmos, métricas y umbrales | Requieren evaluación y aprobación. | Pendiente |
| Esquema definitivo, recursos y regiones | Requieren validación técnica. | Pendiente |

## 17. Resultado esperado
Sanova deberá funcionar como un prototipo web modular del sector salud, con dos módulos de análisis médico, modelos evaluados, API REST documentada, PostgreSQL en Supabase, frontend en Vercel y backend en Render, cumpliendo los requisitos de calidad, seguridad, privacidad y responsabilidad médica.
