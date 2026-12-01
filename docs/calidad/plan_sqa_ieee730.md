# Plan de Aseguramiento de la Calidad del Software (SQA — IEEE 730) y Requerimientos Verificables

**Proyecto:** Trusted Data Lab — Observatorio de Datos Escolares (Colima, México)  
**Asignatura:** Calidad en los Sistemas de Información (IFC-1008) — Mtra. Isis Sarai Espinosa Lozano  
**Estudiante:** Yair Alejandro Molina Díaz (23460519)  
**Estándar de referencia:** IEEE Std 730 (*Software Quality Assurance Processes*)

---

## 1. Propósito y Alcance
Asegurar la confiabilidad, reproducibilidad, integridad de datos, privacidad y trazabilidad de todo el ciclo de vida del observatorio **Trusted Data Lab** (capas Bronce, Plata, Cuarentena, Oro, Linaje, Laboratorio Estadístico y Publicación en Zenodo).

## 2. Roles y Responsabilidades
* **Ingeniería de Datos / Calidad (`Yair Alejandro Molina Díaz`):** diseño e implementación de extractores éticos, puertas de calidad Pandera, pruebas automatizadas (`pytest`), monitoreo de CI (`GitHub Actions`), registro PSP de tiempo/defectos y auditoría de cumplimiento normativo.
* **Revisión docente y auditoría cruzada:** validación en paralelo por los tres docentes (**Mtro. Armando Román Gallardo Heredia**, **Mtro. Joel / Mtro. Mónico Sánchez Velasco** y **Mtra. Isis Sarai Espinosa Lozano**) y evaluación entre pares.

## 3. Estándares, Métricas y Puertas de Calidad
| Puerta | Ubicación | Controles Automatizados | Acción ante Fallo |
| :---: | :--- | :--- | :--- |
| **Puerta 1** | Bronce → Plata (`calidad.py`, `plata_geo.py`) | Esquemas Pandera (`lazy=True`), tipos, rangos, unicidad, contención espacial Colima y conciliación contable exacta (`entrada == Plata + Cuarentena`). | Segregación auditable a `datos/cuarentena/`; aborto si discrepancia ≠ 0. |
| **Puerta 2** | CI/CD (`.github/workflows/procesar.yml`) | `run.py`, `ruff` (linter), `pytest --cov` (pruebas unitarias y cobertura) y revisión de secretos. | Bloqueo de integración automática y estado rojo en GitHub Actions. |
| **Puerta 3** | Laboratorio Estadístico (`laboratorio/`) | Estacionariedad (ADF), residuos de pronóstico (**Ljung-Box**), normalidad de residuos DoE (**Shapiro-Wilk**) y normalidad multivariada (**Mardia**). | Si un supuesto falla (ej. Mardia en series económicas), se aplica método robusto (**Traza de Pillai + Kruskal-Wallis**) y se documenta explícitamente. |

## 4. Requerimientos Verificables del Observatorio

| ID | Requerimiento (Necesario, No Ambiguo, Verificable, Rastreable) | Criterio / Forma de Comprobación | Estado |
| :---: | :--- | :--- | :---: |
| **REQ-01** | El sistema deberá capturar series oficiales de INEGI y Banxico con ≥ 36 periodos continuos, `User-Agent` identificable y pausas ≥ 2.0 s. | Ejecución de `src/validar_bronce.py` (0 meses faltantes) y revisión de `src/extractor.py`. | **Cumplido** |
| **REQ-02** | Ningún registro crudo podrá descartarse en silencio; `entrada == Plata + Cuarentena` deberá cumplirse con discrepancia `0`. | `PuertaCalidad.conciliar()` y `tests/test_pipeline.py::test_conciliacion_falla_si_hay_descuadre`. | **Cumplido** |
| **REQ-03** | Las tablas de Capa Plata DENUE deberán eliminar los 29 campos personales/domiciliarios y la Capa Oro no expondrá coordenadas individuales. | `tests/test_geo_pipeline.py::test_minimizacion_datos_personales_en_plata_real` y `tests/test_linaje.py::test_oro_sin_puntos_ni_coordenadas_individuales`. | **Cumplido** |
| **REQ-04** | Toda fila en Capa Oro deberá ser rastreable hasta sus archivos crudos en Bronce con hash SHA-256 verificable. | `trazar(id_registro)` y `verificar_muestra_linaje()` (`20/20` local, `8/8` CI). | **Cumplido** |
| **REQ-05** | Las optimizaciones del pipeline deberán conservar equivalencia matemática (`atol=1e-9`) sobre las 11 tablas de salida y manejar 6/6 escenarios de falla. | `src/pipeline/equivalencia.py` (`11/11`, `max_diff=0.0`) y `tests/test_escenarios_falla.py`. | **Cumplido** |
| **REQ-06** | El laboratorio estadístico deberá comparar 4 modelos de pronóstico en prueba, ejecutar DoE $2^3$ real y correr PCA + MANOVA con validación de supuestos. | Ejecución reproducible de `laboratorio/ejecutar_laboratorio.py` y notebooks `01`–`03`. | **Cumplido** |

## 5. Reporte de Problemas, Control de Versiones y Gestión de Riesgos
* **Sistema de reporte de problemas:** bitácora PSP individual `calidad/defectos-yair-molina.csv` (`D01`–`D30`) + cierre de hallazgos mediante commits atómicos en Git.
* **Control de versiones:** Git + GitHub con etiquetas inmutables por entrega (`e0`, `e1`, `e2`, `e3`, `e4`) y exclusión estricta de `.env` y binarios pesados DENUE (`*.zip`) en `.gitignore`.
* **Riesgos y mitigación:** indisponibilidad temporal de APIs públicas (mitigado con timeouts controlados y capa Bronce inmutable), exposición de tokens (mitigado con variables de entorno y enmascarado `***MASKED***`), y ruido de CI en pruebas de tiempo (margen amplio y bandera `CI=true`).
