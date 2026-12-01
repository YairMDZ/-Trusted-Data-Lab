# Entrega E4 · Trusted Data Lab (Observatorio de Datos Escolares — Colima)

**Equipo / Integrante:** Yair Alejandro Molina Díaz (23460519)  
**Etiqueta:** `e4` · **Institución:** TecNM — Instituto Tecnológico de Colima  
**Docentes:** Mtro. Armando Román Gallardo Heredia (Ingeniería de Datos) · Mtro. Mónico Sánchez Velasco / Mtro. Joel (Análisis Estadístico) · Mtra. Isis Sarai Espinosa Lozano (Calidad en los Sistemas de Información)  
**Dataset publicado (Zenodo v1.0.1, CC BY 4.0):** [`10.5281/zenodo.24660077`](https://doi.org/10.5281/zenodo.24660077) (todas las versiones: [`10.5281/zenodo.24658772`](https://doi.org/10.5281/zenodo.24658772))  
**Tablero interactivo local:** `python src/ui/server.py --port 8050` *(despliegue en URL pública pendiente de activación externa)*

---

## Resumen en tres líneas
Trusted Data Lab es un observatorio automatizado con arquitectura Medallion (Bronce → Plata → Cuarentena → Oro + Linaje SHA-256) que integra series oficiales de INEGI y Banxico con el DENUE y el Marco Geoestadístico de Colima para apoyar decisiones de compra y ubicación en puestos escolares. Integra pronósticos de series de tiempo (Holt-Winters ganador, `MAPE 0.21 %`), diseño experimental factorial $2^3$ (`−96.5 %` tiempo óptimo vs. peor) y análisis multivariado (PCA `79.25 %` + MANOVA Pillai `0.451`), auditados bajo IEEE 730, ISO/IEC 25010/25012, MoProSoft/CMMI y 43 pruebas automáticas en CI. El dataset curado sin datos personales está publicado en Zenodo bajo licencia CC BY 4.0 con reproducibilidad verificada en clon limpio.

---

## Ingeniería de Datos (Mtro. Armando Román Gallardo Heredia)

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
| :--- | :--- | :--- |
| **Arquitectura Medallion, fuentes y limpieza (E0–E1)** | [`src/pipeline/run.py`](../../src/pipeline/run.py), [`docs/E1/reporte_calidad.md`](../E1/reporte_calidad.md), [`docs/E1/diccionario_datos.md`](../E1/diccionario_datos.md) | Conciliación exacta `104,653 = 11,650 + 93,003` (0 discrepancias, 0 violaciones Pandera). |
| **Fuente especializada geoespacial, ética y linaje (E2)** | [`src/denue/plata_geo.py`](../../src/denue/plata_geo.py), [`src/pipeline/linaje.py`](../../src/pipeline/linaje.py), [`docs/etica-datos.md`](../etica-datos.md) | 4,504 establecimientos (10 mun., 26 loc., 487 AGEBs), −29 campos PII, 19,250 registros con linaje SHA-256. |
| **Optimización medida y publicación Zenodo (E3)** | [`docs/E3/optimizacion.md`](../E3/optimizacion.md), [`docs/E3/datasheet.md`](../E3/datasheet.md), [`CITATION.cff`](../../CITATION.cff) | `42.42 s → 18.24 s` (−57.0 %), RAM −15.8 %, equivalencia `11/11` (`max_diff=0.0`), DOI `10.5281/zenodo.24660077`. |
| **Reporte técnico final y manual operativo (E4)** | [`docs/reporte-final.pdf`](../reporte-final.pdf), [`docs/E4/presentacion-demo-day.pdf`](presentacion-demo-day.pdf), [`docs/E4/pitch-demo-day.md`](pitch-demo-day.md) | Reproducible por terceros paso a paso + modelo de negocio y sostenibilidad (`≈ $0 USD/mes`). |

---

## Análisis Estadístico para Ciencia de Datos (Mtro. Mónico Sánchez Velasco / Mtro. Joel)

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
| :--- | :--- | :--- |
| **Series de tiempo y 4 modelos de pronóstico (U3 / E1)** | [`laboratorio/01_series_pronosticos.ipynb`](../../laboratorio/01_series_pronosticos.ipynb), [`laboratorio/figuras/03_modelos_y_pronostico.png`](../../laboratorio/figuras/03_modelos_y_pronostico.png) | Descomposición multiplicativa, ADF, ACF/PACF/CCF; gana **Holt-Winters** (`MAE=0.315`, `RMSE=0.373`, `MAPE=0.209 %`); Ljung-Box aprobado (`p=0.499`). |
| **Experimento factorial $2^3$, $3\times 2$ y $2^{4-1}$ (U4 / E2)** | [`laboratorio/02_experimento_factorial.ipynb`](../../laboratorio/02_experimento_factorial.ipynb), [`laboratorio/figuras/04_doe_interacciones.png`](../../laboratorio/figuras/04_doe_interacciones.png) | 16 corridas aleatorizadas en 2 bloques (`R²=0.9971`, Shapiro `p=0.434`), óptimo `Parquet+usecols+Vectorizado` (`−96.5 %`), matriz $2^{4-1}$ (Res. IV, 50 % ahorro) y confirmación (5 corridas). |
| **Normalidad multivariada, PCA y MANOVA (U5 / E3)** | [`laboratorio/03_multivariado_pca_manova.ipynb`](../../laboratorio/03_multivariado_pca_manova.ipynb), [`laboratorio/figuras/05_multivariado_pca_manova.png`](../../laboratorio/figuras/05_multivariado_pca_manova.png) | 5 variables (`n=419`), Mardia + Q-Q Mahalanobis (Puerta 3 activada → Pillai robusto + Kruskal-Wallis), PCA `PC1+PC2 = 79.25 %`, MANOVA Wilks `0.5504` / Pillai `0.4510` (`p < 0.0001`). |
| **Reporte de inteligencia de 2 páginas para cliente (E4)** | [`docs/reporte-inteligencia-cliente.pdf`](../reporte-inteligencia-cliente.pdf) | 3 hallazgos principales en lenguaje claro, incertidumbre comunicada honestamente y recomendaciones accionables. |

---

## Calidad en los Sistemas de Información (Mtra. Isis Sarai Espinosa Lozano)

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
| :--- | :--- | :--- |
| **Plan SQA (IEEE 730) y requerimientos verificables** | [`docs/calidad/plan_sqa_ieee730.md`](../calidad/plan_sqa_ieee730.md) | 3 puertas de calidad documentadas + 6 requerimientos verificables `REQ-01` a `REQ-06`. |
| **Fiabilidad, seguridad, ISO/IEC 25010 y 25012** | [`docs/calidad/evaluacion_iso_25010_25012.md`](../calidad/evaluacion_iso_25010_25012.md) | Disponibilidad `99.95 %`, 0 secretos, `pip-audit` documentado, cuadro ISO 9126 / SQuaRE / ISO 9001 y evaluación cuantitativa 25010/25012. |
| **MoProSoft, CMMI, PSP, DataOps y Sello TDL** | [`docs/calidad/modelos_proceso_tendencias_sello.md`](../calidad/modelos_proceso_tendencias_sello.md), [`calidad/tiempo-yair-molina.csv`](../../calidad/tiempo-yair-molina.csv), [`calidad/defectos-yair-molina.csv`](../../calidad/defectos-yair-molina.csv) | Nivel 2 Gestionado, retrospectiva PSP (`600 min`, `D01–D30`), ensayo DataOps y evidencia de los 6 criterios del Sello TDL. |
| **Puerta 2 en CI (`ruff` + `pytest --cov`)** | [`.github/workflows/procesar.yml`](../../.github/workflows/procesar.yml), [`tests/test_laboratorio_y_cobertura.py`](../../tests/test_laboratorio_y_cobertura.py) | Linter `ruff` sin errores críticos y suite de 43 pruebas con cobertura sobre `src/pipeline` y `laboratorio`. |

---

## Relatoría Final y Uso de IA Generativa
* **Relatoría final integrada:** Sección 6 de [`docs/reporte-final.pdf`](../reporte-final.pdf) (síntesis E0–E4 cubriendo las tres materias) y relatoría de etapa [`docs/relatoria-E3.md`](../relatoria-E3.md).
* **Declaración de uso de IA generativa:** Durante el desarrollo de E1–E4 se utilizó **Antigravity (asistente de programación basado en Gemini)** como apoyo para redacción de código modular en Python, generación de pruebas sintéticas `pytest`, diseño de plantillas HTML/PDF y estructuración documental. Todas las decisiones arquitectónicas, ejecuciones de código, mediciones (`cProfile`, `pytest`, laboratorio estadístico), publicación en Zenodo y revisión final fueron validadas y comprendidas directamente por el estudiante para su defensa individual en el Demo Day.

## Issues / Hallazgos Atendidos
* Cierre de falla en CI (`.github/workflows/procesar.yml`) al ejecutar linaje sin ZIP DENUE en clon limpio → resuelto en `src/pipeline/linaje.py` preservando manifiesto SHA-256 desde `denue_colima_metadata_*.json` y omitiendo auditoría de ZIP ausente.
* Integración de las capas faltantes de Análisis Estadístico (`laboratorio/`), Calidad normativa (`docs/calidad/`) y Reporte de Inteligencia de 2 páginas (`docs/reporte-inteligencia-cliente.pdf`) en el cierre E4.
