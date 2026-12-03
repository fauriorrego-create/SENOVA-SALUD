# PROJECT_SPEC.md — Sanova
> **Etapa SDD:** 2. Especificación. **Propósito:** definir el alcance, requisitos y criterios de verificación del sistema.

| Campo | Valor |
|---|---|
| Proyecto | Sanova |
| Sector | Salud |
| Versión | 1.9 |
| Responsable | Equipo de desarrollo Sanova |
| Fecha | 2026-11-26 |
| Estado | Aprobado (prototipo académico integrado) |

## 1. Descripción general
Sanova es un prototipo académico web del sector salud que utiliza Machine Learning, Deep Learning y visión artificial para apoyar el análisis de radiografías (rayos X) y resultados de laboratorio, facilitando la identificación de posibles alteraciones médicas sin sustituir el diagnóstico profesional.

## 2. Objetivos
**Objetivo general:** desarrollar una aplicación web basada en inteligencia artificial que facilite el análisis de radiografías y resultados de laboratorio, garantizando calidad, seguridad y privacidad.
**Objetivos específicos:**
1. Implementar y evaluar modelos de Deep Learning para el análisis radiográfico. Desarrollar el análisis de laboratorio mediante reglas verificadas y Machine Learning cuando corresponda.
2. Preparar datasets autorizados, anonimizados y representativos. Implementar React con Feature Architecture y FastAPI con Clean Architecture.
3. Integrar PostgreSQL en Supabase y desplegar el sistema en Vercel y Render. Verificar el funcionamiento, rendimiento y fiabilidad mediante pruebas documentadas.

## 3. Usuarios y necesidades
**Usuarios:** profesionales de la salud, estudiantes, investigadores y público general. **Problema:** dificultad para interpretar imágenes radiográficas y comprender resultados de laboratorio. **Necesidad:** disponer de herramientas tecnológicas que faciliten la identificación de posibles alteraciones médicas. **Beneficio esperado:** obtener información orientativa, comprensible y accesible mediante inteligencia artificial. El acceso será libre, sin autenticación ni gestión de roles; los perfiles representan públicos destinatarios.

## 4. Alcance
**Incluye:** inicio y navegación; carga, validación, previsualización y análisis radiográfico; ingreso, validación e interpretación de laboratorio; entrenamiento y evaluación de IA; resultados y advertencias; API REST y Swagger UI; catálogos y metadatos en PostgreSQL; pruebas, documentación y despliegue en Vercel, Render y Supabase.
**No incluye:** diagnósticos definitivos, prescripciones, tratamientos, usuarios, pacientes, historias clínicas, citas, facturación, almacenamiento permanente de datos médicos individuales, lesiones cutáneas, módulos independientes de predicción de enfermedades, aplicaciones móviles, Docker, Figma, APIs externas de IA ni reentrenamiento con datos de usuarios.

## 5. Requisitos funcionales

| ID | Requisito | Entrada | Salida esperada |
|---|---|---|---|
| RF-001 | Visualizar página principal. | Acceso al sistema. | Presentación de Sanova. |
| RF-002 | Navegar entre módulos. | Selección del módulo. | Vista correspondiente. |
| RF-003 | Validar formularios. | Datos ingresados. | Aceptación o mensajes de error. |
| RF-004 | Mostrar procesamiento. | Solicitud de análisis. | Indicador de carga. |
| RF-005 | Iniciar nuevo análisis. | Acción del usuario. | Limpieza de datos anteriores. |
| RF-011 | Cargar radiografía. | Archivo de imagen. | Imagen recibida. |
| RF-012 | Validar radiografía. | Imagen cargada. | Formato, tamaño e integridad verificados. |
| RF-013 | Previsualizar radiografía. | Imagen válida. | Vista previa. |
| RF-014 | Preprocesar radiografía. | Imagen validada. | Imagen normalizada. |
| RF-015 | Analizar radiografía. | Imagen procesada. | Hallazgos soportados por el modelo. |
| RF-016 | Visualizar análisis radiográfico. | Resultado de inferencia. | Hallazgos, puntuación, versión y limitaciones. |
| RF-023 | Seleccionar prueba de laboratorio. | Tipo de prueba. | Formulario correspondiente. |
| RF-024 | Ingresar resultados. | Valores y unidades. | Datos recibidos. |
| RF-025 | Validar resultados. | Datos de laboratorio. | Valores y unidades compatibles. |
| RF-026 | Comparar referencias. | Valores y contexto. | Clasificación según intervalo aplicable. |
| RF-027 | Analizar resultados. | Datos validados. | Posibles alteraciones y patrones. |
| RF-028 | Visualizar análisis de laboratorio. | Resultado procesado. | Interpretación orientativa. |
| RF-029 | Verificar backend. | Consulta de estado. | Disponibilidad del servicio. |
| RF-030 | Verificar modelos. | Solicitud de análisis. | Disponibilidad o error controlado. |
| RF-031 | Gestionar errores. | Fallo o entrada inválida. | Mensaje comprensible. |
| RF-032 | Eliminar datos temporales. | Finalización o error. | Archivos temporales eliminados. |
| RF-033 | Mostrar advertencias. | Acceso y análisis. | Avisos médicos y de privacidad. |
| RF-034 | Documentar API REST. | Consulta de Swagger UI. | Endpoints y contratos disponibles. |
| RF-035 | Consultar catálogos y referencias. | Solicitud de información. | Datos vigentes desde PostgreSQL. |
| RF-036 | Registrar metadatos técnicos. | Evento o modelo autorizado. | Registro técnico íntegro. |
| RF-037 | Verificar base de datos. | Consulta de conexión. | Disponibilidad o error controlado. |
Los identificadores RF-006 a RF-010 y RF-017 a RF-022 están retirados y no se reutilizan.

## 6. Requisitos no funcionales

| ID | Categoría | Condición verificable |
|---|---|---|
| RNF-001 | Rendimiento | Radiografías ≤ 15 s y laboratorio ≤ 3 s (propuesto, sujeto a pruebas en Render). |
| RNF-002 | Concurrencia | Controlar solicitudes simultáneas y consumo de recursos. |
| RNF-003 | Seguridad | Validar solicitudes, datos y archivos antes del procesamiento. |
| RNF-004 | Privacidad | No almacenar datos médicos individuales en BD, logs ni almacenamiento persistente del navegador. |
| RNF-005 | Usabilidad | Permitir completar los análisis mediante una interfaz comprensible. |
| RNF-006 | Accesibilidad | Aplicar contraste, etiquetas y navegación por teclado; objetivo WCAG 2.1 AA. |
| RNF-007 | Compatibilidad | Diseño responsive desde 360 px y navegadores modernos. |
| RNF-008 | Mantenibilidad | Cumplir arquitecturas y convenciones establecidas. |
| RNF-009 | Modularidad | Mantener independientes los dos módulos. |
| RNF-010 | Fiabilidad | Aislar fallos de servicios no relacionados. |
| RNF-011 | Integridad | Garantizar correspondencia entre entrada, método y resultado. |
| RNF-012 | Calidad de IA | Evaluar modelos con datos independientes y métricas aprobadas. |
| RNF-013 | Reproducibilidad | Documentar versiones, semillas, parámetros y transformaciones. |
| RNF-014 | Interoperabilidad | Mantener contratos REST válidos mediante OpenAPI. |
| RNF-015 | Capacidad de prueba | Ejecutar pruebas unitarias, funcionales e integración. |
| RNF-016 | Recuperabilidad | Recuperar servicios después de fallos controlados. |
| RNF-017 | Responsabilidad médica | Mostrar advertencias y limitaciones en cada resultado. |
| RNF-018 | Trazabilidad | Relacionar requisitos, tareas, pruebas y cambios. |
| RNF-019 | Persistencia | Garantizar integridad referencial, migraciones y acceso seguro. |
| RNF-020 | Despliegue | Verificar comunicación HTTPS/TLS y configuración CORS. |
Los umbrales de rendimiento, concurrencia, cobertura y métricas deberán aprobarse en PLAN.md antes de la evaluación definitiva.

## 7. Tecnologías

| Tecnología | Función | Obligatoria |
|---|---|---|
| React, TypeScript, Vite y Material UI | Interfaz web. | Sí |
| Python, FastAPI y Uvicorn | Backend y servicios REST. | Sí |
| Feature Architecture y Clean Architecture | Organización del sistema. | Sí |
| Axios, Swagger UI y OpenAPI | Comunicación y documentación API. | Sí |
| Scikit-learn y Joblib | Machine Learning para laboratorio. | Según método aprobado |
| PyTorch, Torchvision, OpenCV y Pillow | Deep Learning y procesamiento de radiografías. | Sí |
| NumPy y Pandas | Procesamiento de datos. | Sí |
| Pydantic y Python Multipart | Validación y recepción de archivos. | Sí |
| PostgreSQL, Supabase, SQLAlchemy, Psycopg y Alembic | Base de datos, conexión, persistencia y migraciones. | Sí |
| Pytest y Vitest | Pruebas automatizadas. | Sí |
| VS Code, Antigravity, Jupyter Notebook, Git y GitHub | Desarrollo, experimentación y control de versiones. | Sí |
| Vercel y Render | Despliegue. | Sí |

## 8. Arquitectura propuesta
**Estilo y motivo:** cliente-servidor para separar responsabilidades y facilitar modularidad, seguridad, mantenimiento, escalabilidad y pruebas. **Frontend:** Feature Architecture por funcionalidades y componentes compartidos. **Backend:** Clean Architecture (domain, application, infrastructure, presentation); dependencias hacia el dominio; inferencia en backend y entrenamiento independiente. **Persistencia y comunicación:** PostgreSQL en Supabase solo desde backend; API REST con JSON y multipart/form-data sobre HTTPS; BD mediante TLS.

## 9. Estructura inicial de carpetas

    Sanova/
    ├── frontend/ (src/{app,features/{home,xray-analysis,lab-analysis},shared,assets}, tests/)
    ├── backend/ (app/{domain,application,infrastructure,presentation,main.py}, migrations/, tests/)
    ├── machine_learning/ (datasets/, notebooks/, training/, evaluation/, models/)
    ├── docs/ (CONSTITUTION.md, PROJECT_SPEC.md, PLAN.md, TASKS.md)
    └── README.md, .gitignore

El detalle de carpetas, configuraciones y dependencias se establece en PLAN.md.

## 10. Módulos

### Módulo 1 — Análisis de radiografías (rayos X)
- **Responsabilidad y funciones:** identificar patrones mediante Deep Learning y visión artificial; cargar, validar, previsualizar, eliminar metadatos, normalizar, analizar y presentar resultados.
- **Entrada:** JPG o PNG, máximo 10 MB, edad temporal opcional (días/meses/años) y tipo de estudio (`4` tipos: tórax PA/AP adultos, pediátrico y neonatal). **Salida:** 4 hallazgos exactos en adultos/adultos mayores (neumonía, neumotórax, cardiomegalia, derrame pleural) con puntuación no calibrada, o modo solo visor clínico sin extrapolación en menores de 18 años.
- **Requisitos:** RF-011 a RF-016. **Modelo integrado:** `TorchXRayVision densenet121-res224-all` preentrenado (Apache-2.0, `weights_only=True`, restringido a adultos y adultos mayores ≥ 18 años).

### Módulo 2 — Análisis de resultados de laboratorio
- **Responsabilidad y funciones:** interpretar valores e identificar alteraciones por grupo poblacional (recién nacidos, niños, adolescentes, adultos y adultos mayores); validar, consultar intervalos, comparar y reportar transparencia cuando falte rango verificado.
- **Entrada:** prueba, valores, unidades, contexto y edad temporal opcional en días, meses o años (`0–110`). **Salida:** clasificación por reglas verificadas diferenciadas por edad/sexo/ayuno y, en demostración controlada (`18–80` años), índice continuo ML experimental sin bandas arbitrarias.
- **Requisitos:** RF-023 a RF-028. **Alcance integrado:** 2 pruebas (9 parámetros, `74` referencias verificadas `2026.2-multigrupo-nih-nhlbi-ada`) + `Logistic Regression` calibrada (`CDC NHANES 2021–2023`, solo demostración controlada `18–80`).

## 11. Entidades y datos principales

| Entidad | Atributos principales | Tipo | Propósito |
|---|---|---|---|
| modules | id, name, description, status | Entero, texto | Catálogo de módulos. |
| xray_types | id, name, description, status | Entero, texto | Tipos de radiografía. |
| xray_findings | id, name, description, status | Entero, texto | Hallazgos soportados. |
| lab_tests | id, name, description, status | Entero, texto | Pruebas de laboratorio. |
| lab_parameters | id, lab_test_id, name, unit, status | Entero, texto | Parámetros por prueba. |
| reference_ranges | id, parameter_id, min_value, max_value, context, source, version | Entero, decimal, texto | Intervalos verificados. |
| ai_models | id, module_id, name, version, artifact_hash, status | Entero, texto | Metadatos de modelos. |
| model_metrics | id, model_id, metric_name, metric_value | Entero, texto, decimal | Métricas de evaluación. |
| technical_events | id, module_id, event_type, status, created_at | Entero, texto, fecha | Eventos técnicos no identificables. |
**Relaciones propuestas:** modules 1:N ai_models y technical_events; lab_tests 1:N lab_parameters; lab_parameters 1:N reference_ranges; ai_models 1:N model_metrics.
**Datos temporales:** XrayRequest (imagen y metadatos técnicos), LabRequest (prueba, valores, unidades y contexto), AnalysisResult (resultado, versión, advertencias y puntuación cuando aplique), ErrorResponse (código, mensaje y detalles).
El esquema definitivo, tipos de datos y relaciones (incluidas `xray_types`, `xray_findings`, `modules` y `ai_models`, pendientes de T12) deberán aprobarse antes de crear migraciones. Las entidades temporales no se almacenarán en PostgreSQL.

## 12. Gestión de estado
**Estados:** inicial, cargando, éxito y error; formularios, imágenes y resultados temporales. **Administración:** useState, useEffect y hooks personalizados; Context para configuración no sensible. Limpiar información al iniciar otro análisis o abandonar el módulo. No utilizar localStorage, sessionStorage ni cookies para almacenar datos médicos.

## 13. Interfaz de usuario
**Tipo:** aplicación web responsive en español. **Inicio:** presentación de Sanova y acceso a los dos módulos. **Radiografías:** selector de tipo, carga de imagen, previsualización, análisis y resultados. **Laboratorio:** selección de prueba, formulario, unidades, validaciones y resultados. **Accesibilidad:** contraste adecuado, etiquetas, navegación por teclado y mensajes comprensibles. **Diseño:** componentes reutilizables, indicadores de carga, alertas y advertencias médicas.

## 14. Navegación y flujo
**Radiografías:** seleccionar módulo → cargar imagen → validar → preprocesar → ejecutar inferencia → mostrar hallazgos → eliminar temporales.
**Laboratorio:** seleccionar prueba → ingresar valores y unidades → validar → consultar referencias → analizar → mostrar resultados.
**Rutas frontend:** /, /xray-analysis y /lab-analysis.

| Método | Endpoint (/api/v1) | Función |
|---|---|---|
| GET | /health | Disponibilidad de servicios, modelos y BD. |
| GET | /xray/types | Consultar tipos de radiografías. |
| POST | /xray/analyze | Procesar y analizar radiografía. |
| GET | /lab-results/tests | Consultar pruebas de laboratorio. |
| GET | /lab-results/tests/{id} | Consultar parámetros y referencias. |
| POST | /lab-results/analyze | Analizar resultados de laboratorio. |
Swagger UI estará disponible en /docs durante el desarrollo y protegido o deshabilitado en producción.

## 15. Persistencia de datos
**Datos permanentes:** catálogos, referencias, metadatos, métricas y eventos técnicos autorizados. **Ubicación:** PostgreSQL alojado en Supabase. **Datos temporales:** imágenes, valores clínicos y resultados individuales durante el procesamiento y visualización. **Duración:** conservar información técnica según política aprobada; eliminar temporales al finalizar o ante errores. **Protección:** TLS, variables de entorno, permisos mínimos, consultas parametrizadas y migraciones Alembic. **Modelos y datasets:** archivos independientes, autorizados y versionados; modelos con hash SHA-256. Definir respaldo, recuperación, regiones de proveedores y tratamiento de datos según Ley 1581 de 2012.

## 16. Reglas de negocio
- **RN-001:** analizar únicamente radiografías y pruebas admitidas.
- **RN-002:** completar los campos obligatorios.
- **RN-003:** validar tipos, formatos, valores y unidades.
- **RN-004:** verificar formato, tamaño e integridad de imágenes.
- **RN-005:** rechazar entradas inválidas antes del análisis.
- **RN-006:** utilizar el modelo o método correspondiente a cada módulo.
- **RN-007:** presentar advertencias y limitaciones en cada resultado.
- **RN-008:** no presentar puntuaciones como probabilidades clínicas sin calibración y validación.
- **RN-009:** utilizar intervalos verificables, contextualizados y con fuente documentada.
- **RN-010:** no rechazar valores anormales si son compatibles con la prueba.
- **RN-011:** no conservar información médica individual.
- **RN-012:** no generar resultados ficticios ante errores.
- **RN-013:** utilizar únicamente modelos evaluados, versionados y aprobados.
- **RN-014:** eliminar archivos temporales incluso cuando ocurran errores.
- **RN-015:** no emitir diagnósticos definitivos ni prescripciones.
- **RN-016:** persistir únicamente información técnica autorizada.
- **RN-017:** mantener referencias y modelos activos aprobados y versionados.

## 17. Restricciones negativas
El sistema NO debe incorporar funcionalidades fuera del alcance, sustituir al profesional de salud, presentarse como dispositivo médico certificado, utilizar datos no autorizados, modelos sin evaluar o APIs externas de IA, conservar información médica individual, exponer credenciales o registrar datos sensibles en logs.
Tampoco debe ejecutar inferencias en frontend, conectar frontend directamente a PostgreSQL, modificar arquitectura, tecnologías o esquemas sin aprobación, utilizar Docker o Figma ni reentrenar con datos de usuarios.

## 18. Manejo de errores

| HTTP | Situación | Comportamiento esperado |
|---|---|---|
| 400 | Solicitud incompatible. | Informar incompatibilidad. |
| 413 | Archivo demasiado grande. | Mostrar límite permitido. |
| 415 | Formato no admitido. | Informar formatos válidos. |
| 422 | Datos inválidos o imagen corrupta. | Mostrar errores de validación. |
| 429 | Demasiadas solicitudes. | Solicitar esperar y reintentar. |
| 500 | Error interno. | Mostrar mensaje controlado. |
| 503 | Modelo, referencia o BD no disponible. | Informar indisponibilidad. |
Las respuestas incluirán código, mensaje y detalles de validación sin revelar información interna o sensible.

## 19. Criterios de aceptación

| ID | Condición verificable | Pruebas |
|---|---|---|
| CA-001 | Navegación funcional entre módulos. | CP-001 |
| CA-002 | Validación y limpieza de formularios. | CP-002, CP-003 |
| CA-003 | Indicadores de procesamiento visibles. | CP-003 |
| CA-005 | Análisis radiográfico completo. | CP-006, CP-007 |
| CA-007 | Análisis de laboratorio con referencias válidas. | CP-010, CP-011 |
| CA-008 | Disponibilidad de backend y modelos verificada. | CP-012, CP-013 |
| CA-009 | Errores gestionados correctamente. | CP-014 |
| CA-010 | Eliminación de archivos temporales. | CP-014 |
| CA-011 | Advertencias médicas y de privacidad visibles. | CP-015 |
| CA-012 | API documentada mediante Swagger UI. | CP-016 |
| CA-013 | Modelos evaluados y reproducibles. | CP-018 |
| CA-014 | Interfaz accesible, usable y compatible. | CP-020 |
| CA-015 | Arquitectura, seguridad y privacidad verificadas. | CP-019, CP-021, CP-022 |
| CA-016 | Rendimiento y concurrencia dentro de límites aprobados. | CP-017 |
| CA-017 | Integridad y recuperación verificadas. | CP-023 |
| CA-018 | Contratos, pruebas y documentación trazables. | CP-024 |
| CA-019 | Persistencia íntegra y segura. | CP-025 |
| CA-020 | Disponibilidad y recuperación de BD. | CP-026 |
| CA-021 | Despliegues operativos y seguros. | CP-027 |

## 20. Casos de prueba

| ID | Requisito | Escenario | Resultado esperado |
|---|---|---|---|
| CP-001 | RF-001/002 | Navegar entre módulos. | Vista correcta. |
| CP-002 | RF-003 | Formulario incompleto. | Validaciones visibles. |
| CP-003 | RF-004/005 | Analizar y reiniciar. | Carga y limpieza correctas. |
| CP-006 | RF-011 a 016 | Radiografía válida. | Hallazgos orientativos. |
| CP-007 | RF-012 | Imagen inválida. | Rechazo controlado. |
| CP-010 | RF-023 a 028 | Valores válidos de laboratorio. | Interpretación según referencias. |
| CP-011 | RF-025 | Unidades incompatibles. | Validación y rechazo. |
| CP-012 | RF-029 | Consultar disponibilidad. | Estado verificable. |
| CP-013 | RF-030 | Modelo no disponible. | Error 503. |
| CP-014 | RF-031/032 | Interrumpir procesamiento. | Error controlado y limpieza. |
| CP-015 | RF-033, RNF-017 | Consultar advertencias. | Avisos visibles. |
| CP-016 | RF-034, RNF-014 | Probar Swagger UI. | Contratos correctos. |
| CP-017 | RNF-001/002 | Ejecutar solicitudes simultáneas. | Límites respetados. |
| CP-018 | RNF-012/013 | Evaluar datos independientes. | Métricas reproducibles. |
| CP-019 | RNF-004 | Inspeccionar almacenamiento y logs. | Sin datos médicos persistentes. |
| CP-020 | RNF-005 a 007 | Probar navegadores y resoluciones. | Interfaz usable y adaptable. |
| CP-021 | RNF-003 | Cargar archivo malicioso. | Rechazo seguro. |
| CP-022 | RNF-008/009 | Revisar arquitectura. | Separación de responsabilidades. |
| CP-023 | RNF-010/011/016 | Simular fallos de servicios. | Recuperación e integridad. |
| CP-024 | RNF-014/015/018 | Revisar contratos y evidencias. | Trazabilidad verificable. |
| CP-025 | RF-035/036, RNF-019 | Consultar y registrar datos permitidos. | Persistencia íntegra. |
| CP-026 | RF-037, RNF-019 | Interrumpir y restaurar BD. | Error controlado y recuperación. |
| CP-027 | RNF-020 | Probar Vercel, Render y Supabase. | Servicios operativos y seguros. |
Los IDs CA-004, CA-006, CP-004, CP-005, CP-008 y CP-009 están retirados y no se reutilizan.

## 21. Instrucciones para la IA
1. Consultar CONSTITUTION.md, PROJECT_SPEC.md, PLAN.md y TASKS.md; respetar tecnologías, arquitecturas, requisitos y restricciones.
2. Implementar solo los dos módulos y ejecutar tareas individualmente según dependencias; solicitar autorización ante contradicciones o cambios críticos.
3. Informar cambios, archivos y requisitos relacionados; registrar pruebas ejecutadas, evidencias, errores y pendientes sin inventar resultados médicos, métricas ni éxitos.

## 22. Orden recomendado de implementación
1. Preparación: documentación SDD, GitHub, entornos y arquitecturas.
2. Desarrollo: PostgreSQL en Supabase, datasets, modelos, casos de uso y API REST.
3. Integración: frontend, módulos, servicios, modelos y persistencia.
4. Validación: pruebas funcionales, seguridad, rendimiento, privacidad y evaluación de modelos.
5. Entrega: documentación, despliegue en Vercel y Render, verificación y aprobación.

## 23. Resultado esperado
Obtener una aplicación web funcional del sector salud que permita analizar radiografías y resultados de laboratorio mediante inteligencia artificial, con resultados orientativos, frontend React en Vercel, backend FastAPI en Render y PostgreSQL en Supabase, sin sustituir el diagnóstico profesional.

## 24. Definición de terminado
- [x] Los dos módulos y requisitos obligatorios están implementados.
- [x] Las arquitecturas y restricciones establecidas se respetan.
- [ ] Los modelos cumplen evaluación clínica propia y umbrales definitivos (radiografías con benchmarks de terceros; lab ML solo demostración controlada).
- [ ] Los criterios de aceptación y casos de prueba están verificados (pendiente CP-027 despliegue nube).
- [x] PostgreSQL, migraciones, integridad y RLS en Supabase están verificados.
- [x] La API REST está documentada mediante Swagger UI.
- [x] Los controles de seguridad, privacidad y eliminación temporal están verificados.
- [ ] Los despliegues en Vercel y Render están operativos.
- [x] Los errores, limitaciones y evidencias están documentados.
- [ ] La documentación SDD está actualizada y la entrega aprobada por el equipo.
**Estado:** En validación final (prototipo académico operativo en local + Supabase)

## 25. Registro de cambios

| Versión | Fecha | Modificación | Responsable |
|---|---|---|---|
| 1.0–1.6 | 2026-11-26 | Especificación inicial, dos módulos, BD, 25 apartados SDD y compactación. | Equipo Sanova |
| 1.7 | 2026-11-26 | Aprobación para fase de preparación y registro de relaciones pendientes en T12. | Equipo Sanova |
| 1.8 | 2026-11-26 | Integración de DenseNet-121 preentrenado, reglas de laboratorio y demo ML controlada. | Equipo Sanova |
| 1.9 | 2026-11-26 | Cobertura de 5 grupos poblacionales (`74` referencias, `4` tipos RX con control pediátrico/neonatal) y rediseño visual integral. | Equipo Sanova |
| 2.0 | 2026-12-02 | Validador estricto de radiografías de tórax en 2 capas (cromaticidad/anatomía OpenCV + OOD BatchNorm en DenseNet-121; `POST /api/v1/xray/validate`) y carga/autocompletado de exámenes de laboratorio en memoria (`POST /api/v1/lab-results/extract` con PDF/TXT/CSV + OCR local `tesseract.js`). | Equipo Sanova |
