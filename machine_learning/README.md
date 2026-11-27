# Entorno de Inteligencia Artificial — Sanova

Esta carpeta aloja los recursos independientes de experimentación, preparación de datos, entrenamiento y evaluación de modelos de Machine Learning, Deep Learning y visión artificial para **Sanova**, separados de la capa de inferencia del backend.

## Estructura
- `datasets/`: almacenamiento local de datasets autorizados y anonimizados (excluido de Git mediante `.gitignore`).
- `notebooks/`: cuadernos de Jupyter Notebook para exploración y análisis reproducible.
- `training/`: scripts reproducibles de preprocesamiento y entrenamiento.
- `evaluation/`: scripts y reportes técnicos de evaluación con datos independientes.
- `models/`: artefactos locales de modelos entrenados (binarios excluidos de Git; documentación y hashes SHA-256 en `docs/models/`).
- `tests/`: pruebas técnicas de verificación del entorno.

## Configuración actual (T06)
- Intérprete: Python `3.14.8` (entorno virtual `machine_learning/.venv`).
- Dispositivo configurado inicialmente: **CPU** (`torch 2.15.0+cpu`, `torchvision 0.29.2+cpu`).
- Estado: entorno verificado sin descarga de datasets, sin pesos preentrenados y sin modelos entrenados (pendientes de aprobación en `T08`–`T11` y `T15`–`T17`).

## Instalación y verificación
```powershell
python -m venv machine_learning\.venv
.\machine_learning\.venv\Scripts\python.exe -m pip install -r machine_learning\requirements.txt
.\machine_learning\.venv\Scripts\pytest.exe machine_learning\tests -v
```

## Ejecución de Jupyter Notebook
```powershell
.\machine_learning\.venv\Scripts\jupyter.exe notebook --notebook-dir=machine_learning\notebooks
```
