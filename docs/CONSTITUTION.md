**Proyecto:** Sanova    
Versión: 1.0
**Responsable:** Adrian Villadiego Berrio, Fauricio Orrego Serna y Luis Zapata Sulbaran
**Fecha:** 26/11/2026  
**Metodología:** Spec-Driven Development (SDD)  
---
## 1. Propósito
Sanova es un prototipo web del sector salud que utiliza inteligencia artificial, ML, DL y visión artificial para apoyar el análisis de radiografías (rayos X) y resultados de laboratorio, sin sustituir el diagnóstico médico. Esta constitución establece los lineamientos para el equipo de desarrollo y los agentes de IA.

## 2. Tecnologías obligatorias
| Área | Tecnologías | Finalidad |
|---|---|---|
| Frontend | React, TypeScript, Vite y Material UI | Desarrollo de la interfaz web. |
| Backend | Python, FastAPI y Uvicorn | Servicios y lógica de negocio. |
| Arquitectura | Feature Architecture y Clean Architecture | Organización y separación de responsabilidades. |
| API REST | Axios, Swagger UI y OpenAPI | Comunicación, documentación y pruebas de endpoints. |
| Machine Learning | Scikit-learn y Joblib | Análisis de resultados de laboratorio. |
| Deep Learning | PyTorch y Torchvision | Análisis y clasificación de radiografías. |
| Visión artificial | OpenCV y Pillow | Procesamiento de imágenes médicas. |
| Análisis de datos | NumPy y Pandas | Preparación y procesamiento de datos clínicos. |
| Validación | Pydantic y Python Multipart | Validación de datos y archivos. |
| Base de datos | PostgreSQL, Supabase, SQLAlchemy, Psycopg y Alembic | Persistencia y gestión de datos autorizados. |
| Pruebas | Pytest y Vitest | Verificación del funcionamiento del sistema. |
| Desarrollo | VS Code, Antigravity y Jupyter Notebook | Desarrollo y entrenamiento de modelos. |
| Control de versiones | Git y GitHub | Gestión de cambios y colaboración. |
| Despliegue | Vercel y Render | Publicación del frontend y backend. |

Verificar la compatibilidad de las dependencias antes de su instalación. Los modelos y algoritmos deberán seleccionarse según su rendimiento y pertinencia para el análisis médico.

## 3. Principios de desarrollo
- **Metodología SDD:** especificar, planificar, implementar y verificar el desarrollo según los documentos CONSTITUTION, PROJECT_SPEC, PLAN y TASKS.
- **Arquitectura:** aplicar Feature Architecture en el frontend y Clean Architecture en el backend, separando dominio, aplicación, infraestructura y presentación.
- **Calidad del código:** aplicar SOLID, DRY, KISS y YAGNI, garantizando modularidad, reutilización y mantenibilidad.
- **Análisis de radiografías:** utilizar Deep Learning y visión artificial para procesar imágenes radiográficas e identificar posibles hallazgos médicos, respetando los límites poblacionales de cada modelo (adultos/adultos mayores en DenseNet-121; visor clínico sin extrapolación en población pediátrica y neonatal).
- **Análisis de laboratorio:** utilizar reglas verificadas diferenciadas por grupo poblacional (recién nacidos, niños, adolescentes, adultos y adultos mayores) y Machine Learning controlado únicamente dentro de su rango etario validado.
- **Calidad de los datos:** utilizar datasets autorizados, anonimizados y representativos, separando los datos de entrenamiento, validación y prueba.
- **Fiabilidad de los modelos:** evaluar, documentar y versionar los modelos, considerando métricas, sesgos y limitaciones antes de su integración.
- **Comunicación y validación:** implementar API REST mediante FastAPI, validar solicitudes con Pydantic y documentar endpoints con Swagger UI y OpenAPI.
- **Seguridad y privacidad:** proteger la información médica, garantizar la integridad de PostgreSQL en Supabase y evitar el almacenamiento permanente de datos médicos individuales.
- **Pruebas y manejo de errores:** ejecutar pruebas unitarias, funcionales, de integración y regresión, controlando excepciones y resultados incorrectos.
- **Responsabilidad médica:** presentar resultados orientativos sin sustituir el diagnóstico de un profesional de la salud.

**Ejemplo:** La interfaz gráfica no deberá contener la lógica de análisis médico; el procesamiento de radiografías y resultados de laboratorio se realizará desde el backend.

## 4. Convenciones de programación
### Nombres de archivos
- Frontend: PascalCase para componentes (XrayAnalysis.tsx) y camelCase para servicios y funciones auxiliares (labService.ts).
- Backend: snake_case para archivos y módulos (xray_analysis.py, lab_analysis.py).
- Documentación: mayúsculas para archivos SDD (CONSTITUTION.md, PLAN.md).
- Modelos de IA: nombres descriptivos con su versión (xray_model_v1.pt).

### Nombres de variables y funciones
- Utilizar nombres descriptivos en inglés, evitando abreviaturas ambiguas.
- Frontend: camelCase para variables y funciones; PascalCase para componentes y tipos.
- Backend: snake_case para variables y funciones; PascalCase para clases.
- Constantes: UPPER_SNAKE_CASE en ambos entornos.

### Organización del código
- Frontend: Feature Architecture, separando radiografías, laboratorio y componentes compartidos.
- Backend: Clean Architecture, separando dominio, aplicación, infraestructura y presentación.
- Mantener independientes el entrenamiento, la inferencia, la lógica de negocio y la persistencia en PostgreSQL.
- Evitar código duplicado, dependencias innecesarias y credenciales dentro del código fuente.

### Comentarios y documentación
- Documentar funciones complejas, reglas médicas, procesamiento de imágenes y modelos de IA.
- Documentar endpoints mediante Swagger UI y OpenAPI.
- Registrar versiones, métricas y limitaciones de los modelos.
- Mantener actualizada la documentación SDD y evitar comentarios redundantes.

## 5. Restricciones no negociables
El proyecto NO debe:
- Incorporar funcionalidades diferentes al análisis de radiografías (rayos X) y resultados de laboratorio sin aprobación previa.
- Modificar las tecnologías, arquitecturas o estructura de la base de datos sin autorización.
- Emitir diagnósticos médicos definitivos ni recomendar tratamientos.
- Almacenar permanentemente imágenes médicas, resultados individuales o información sensible de los usuarios.
- Utilizar datasets sin autorización, datos sin anonimizar o modelos que no hayan sido evaluados.
- Utilizar Docker, Figma ni APIs externas de inteligencia artificial.
- Exponer credenciales, variables de entorno o información confidencial.
- Implementar la lógica de análisis médico directamente en el frontend.
- Desplegar funcionalidades sin pruebas y validaciones previas.
- Realizar cambios que contradigan los documentos SDD establecidos.

## 6. Reglas de seguridad y privacidad
- Minimizar datos; evitar identificadores, eliminar metadatos sensibles y archivos temporales incluso ante fallos; no usar almacenamiento persistente del navegador para datos médicos.
- Validar campos, rangos, unidades, contenido, formato, tamaño, dimensiones e integridad de imágenes; rechazar archivos incompatibles o maliciosos.
- CORS restringido, HTTPS fuera de local, límites de solicitudes y recursos, prevención XSS, Swagger restringido en despliegues públicos; errores sin detalles internos.
- BD accesible solo desde backend; consultas parametrizadas, privilegio mínimo, restricciones de integridad, transacciones, migraciones y copias de seguridad verificadas; credenciales en variables de entorno.
- Modelos confiables con SHA-256; no deserializar archivos desconocidos; revisar dependencias con npm audit y pip-audit; logs sin datos médicos, credenciales ni identificadores personales.
- Pruebas con datos sintéticos o autorizados; no compartir datos médicos con agentes IA o servicios externos.
- Referencias: Constitución colombiana art. 15, Ley 1581/2012, Decreto 1074/2015, Ley 1273/2009, ISO/IEC 27001, 27002, 25010 y OWASP Top 10/API Security Top 10; no implican certificación.
- Advertencia visible: Sanova ofrece resultados orientativos y no sustituye diagnóstico, evaluación ni tratamiento profesional.
- Registrar, contener, corregir y verificar incidentes antes de restablecer servicios.

## 7. Reglas para trabajar con IA
La IA debe:
1. Consultar los documentos SDD antes de implementar cualquier cambio.
2. Respetar las tecnologías, arquitecturas y restricciones aprobadas.
3. Limitar el desarrollo al análisis de radiografías (rayos X) y resultados de laboratorio.
4. Ejecutar las tareas de manera progresiva, respetando prioridades y dependencias.
5. No modificar modelos, algoritmos ni estructuras de base de datos sin autorización.
6. Garantizar la seguridad y privacidad de la información médica.
7. No inventar datos clínicos, resultados de análisis, métricas ni funcionalidades.
8. Explicar los cambios realizados, indicando los archivos modificados.
9. Informar errores, dudas o contradicciones antes de continuar.
10. No declarar pruebas, conexiones o despliegues exitosos sin evidencias verificables.
11. Solicitar revisión humana antes de aprobar modelos de IA o cambios críticos.
12. Mantener actualizada la documentación SDD conforme al desarrollo del proyecto.

## 8. Control de versiones
**Herramientas:** Git y GitHub.

**Reglas:**
- Utilizar Conventional Commits (feat, fix, docs, refactor y test) con mensajes claros y descriptivos.
- Mantener la rama main para versiones estables y develop para la integración del desarrollo.
- Crear ramas independientes (feature/*, fix/* y docs/*) según la actividad.
- Integrar cambios mediante Pull Requests, previa revisión y ejecución de pruebas.
- Realizar commits frecuentes al completar actividades funcionales.
- Versionar código, documentación SDD, migraciones, código de entrenamiento/evaluación, configuraciones, arquitecturas, hiperparámetros, métricas, procedencia de datasets, hashes SHA-256 y documentación de modelos (`docs/models/`).
- Mantener los archivos binarios de modelos entrenados fuera de Git mediante `.gitignore` (respaldo local seguro y bucket privado `sanova-models` en Supabase Storage `≤ 50 MB`, verificados por `SHA-256`).
- Excluir credenciales, variables de entorno, información médica y archivos no autorizados mediante `.gitignore`.

## 9. Gestión de cambios
Toda modificación de requisitos, tecnologías, arquitectura, modelos de IA o base de datos deberá:
1. Registrar el cambio propuesto y su justificación.
2. Evaluar su impacto funcional, técnico, médico y de seguridad.
3. Obtener la aprobación del equipo antes de implementar.
4. Actualizar los documentos SDD y componentes afectados.
5. Ejecutar pruebas para verificar el funcionamiento y evitar regresiones.
6. Registrar el cambio mediante Git y mantener su trazabilidad.

No se permitirán modificaciones fuera del alcance aprobado de Sanova sin autorización previa.
## 10. Checklist de aprobación
- [x] Se definió el propósito y alcance de Sanova en el sector salud.
- [x] Se establecieron los módulos de análisis de radiografías y resultados de laboratorio.
- [x] Se definieron las tecnologías y arquitecturas del sistema.
- [x] Se establecieron los principios y convenciones de programación.
- [x] Se documentaron las restricciones y reglas para trabajar con IA.
- [x] Se definió PostgreSQL en Supabase como base de datos.
- [x] Se estableció el despliegue en Vercel y Render.
- [x] Se identificaron los criterios de seguridad, privacidad y responsabilidad médica.
- [x] Se establecieron las reglas de control de versiones y gestión de cambios.
- [x] Se verificó la coherencia entre los documentos SDD.
- [x] La constitución fue revisada y aprobada por el equipo.

**Estado:** Aprobado (prototipo académico integrado)
