# Evaluación Normativa (ISO/IEC 25010, ISO/IEC 25012, ISO 9001), Fiabilidad y Seguridad

**Proyecto:** Trusted Data Lab — Observatorio de Datos Escolares (Colima, México)  
**Asignatura:** Calidad en los Sistemas de Información (IFC-1008) — Mtra. Isis Sarai Espinosa Lozano  
**Fecha de auditoría:** 1 de diciembre de 2026

---

## 1. Fiabilidad y Disponibilidad Medidas (Bitácoras de Captura)

Con base en las ejecuciones históricas reales registradas en `datos/bronce/` y GitHub Actions (`captura.yml` y `denue.yml`, periodo del 8 al 29 de noviembre de 2026 = 21 días):

| Métrica de Fiabilidad | Fórmula / Fuente | Valor Medido | Meta E0 | Estado |
| :--- | :--- | :---: | :---: | :---: |
| **Ejecuciones de captura programada (`captura.yml` + `denue.yml`)** | Capturas válidas registradas en Bronce (8 nov – 29 nov) | **11 exitosas / 0 fallidas** | 0 fallidas | **Cumplida** |
| **Tasa de éxito de captura** | `Exitosas / Totales` | **100.0 %** | ≥ 95.0 % | **Cumplida** |
| **MTBF (Tiempo Medio Entre Fallas — captura)** | `Tiempo total observado / max(fallas, 1)` (cota inferior sin fallas) | **> 504 h (21 días)** | ≥ 168 h | **Cumplida** |
| **MTTR (Tiempo Medio de Reparación — pipeline `procesar.yml`)** | Corrección de falla CI en linaje sin ZIP (`D31`, 29 nov) | **~0.25 h (15 min)** | ≤ 2.0 h | **Cumplida** |
| **Disponibilidad operacional medida ($A$)** | $A = \text{MTBF} / (\text{MTBF} + \text{MTTR})$ | **99.95 %** | ≥ 95.0 % | **Cumplida** |

## 2. Seguridad del Sistema de Información
* **Gestión de secretos:** `0` tokens o credenciales expuestos en el historial ni en el código fuente (`.env` en `.gitignore`; tokens en GitHub Secrets; enmascarado `***MASKED***` verificado por `tests/test_geo_pipeline.py::test_enmascarado_de_token` y revisión automatizada en `publicacion/_subir_zenodo/`).
* **Auditoría de dependencias (`pip-audit`):** ejecutado el 1 de diciembre de 2026 con `pip-audit 2.10.1`; se identificaron alertas en paquetes del entorno global de Python (`certifi`, `pillow`, `jupyterlab`, `notebook`, `dnspython`), documentadas como acción de mantenimiento preventivo (actualizar versiones en entorno virtual de producción). Ninguna vulnerabilidad expone credenciales ni datos personales porque el observatorio opera sin base de usuarios ni exposición pública de puertos en CI.
* **Respaldo de Capa Bronce:** 18 archivos JSON + 2 GeoJSON versionados de forma inmutable en GitHub y metadatos SHA-256 de los ZIP del DENUE respaldados en `datos/linaje/manifiesto_bronce.parquet`.

---

## 3. Antecedentes Normativos: ISO/IEC 9126 vs. SQuaRE (ISO/IEC 25000) vs. ISO 9001

| Norma | Enfoque Principal | Relación con Trusted Data Lab |
| :--- | :--- | :--- |
| **ISO/IEC 9126 (1991/2001)** | Primer modelo histórico de calidad de producto de software (6 características: funcionalidad, fiabilidad, usabilidad, eficiencia, mantenibilidad, portabilidad). | Antecedente conceptual del temario; sustituido formalmente por la serie **SQuaRE**. |
| **ISO/IEC 25000 — SQuaRE (25010 y 25012)** | Familia vigente que reemplaza a 9126: **25010** evalúa el producto software (8 características, incorporando *Seguridad* y *Compatibilidad*) y **25012** evalúa la calidad de los **datos** (15 características inherentes y dependientes del sistema). | Aplicada directamente en las tablas de las secciones 4 y 5 sobre el pipeline y la Capa Oro. |
| **ISO 9001:2015** | Sistema de Gestión de Calidad centrado en el **enfoque a procesos** y mejora continua (ciclo PHVA / PDCA). | Aplicada mediante el ciclo continuo E0→E4, bitácoras PSP, acciones correctivas de defectos (`D01–D30`) y auditoría automatizada en CI. |

---

## 4. Evaluación del Producto Software — ISO/IEC 25010

| Característica ISO/IEC 25010 | Métrica Medida en Trusted Data Lab | Resultado Medido | Calificación |
| :--- | :--- | :--- | :---: |
| **Adecuación funcional** | Cumplimiento de requisitos verificables (`REQ-01` a `REQ-06`) y pruebas funcionales | 6/6 requisitos y 100 % de pruebas aprobadas | **98 / 100** |
| **Eficiencia de desempeño** | Experimento DoE $2^3$ (`96.5 %` mejora óptimo vs peor) + benchmark E3 (`42.42 s → 18.24 s`, `-57.0 %`; RAM `-15.8 %`) | 18.24 s mediana, 662.91 MB RAM pico | **95 / 100** |
| **Compatibilidad** | Interoperabilidad de formatos estándar (Parquet, CSV UTF-8, GeoJSON, `EPSG:4326`/`6372`, `CITATION.cff`) | 100 % legible en pandas, GeoPandas y Zenodo | **96 / 100** |
| **Capacidad de interacción (Usabilidad)** | Documentación paso a paso, `README.md`, `reporte-inteligencia-cliente.pdf` y Centro de Mando local (`src/ui/`) | Operable por terceros; pendiente despliegue en URL pública | **88 / 100** |
| **Fiabilidad** | Disponibilidad medida (`99.95 %`), manejo de fallas simuladas (`6/6`) y 0 errores en corrida normal | `6/6` escenarios controlados, conciliación `0` | **97 / 100** |
| **Seguridad** | Secretos en repositorio (`0`), minimización de 29 campos PII en DENUE, enmascarado de tokens | 0 secretos, 0 PII en Oro/Zenodo (`pip-audit` documentado) | **92 / 100** |
| **Mantenibilidad** | Arquitectura modular (`src/pipeline/`, `src/denue/`, `laboratorio/`), `ruff` 0 errores críticos y cobertura de pruebas | Código modular, linter en verde, pruebas automatizadas | **94 / 100** |
| **Portabilidad** | Ejecución validada en Windows 11 y Ubuntu Linux (`ubuntu-latest` CI), `benchmark.py` multiplataforma | Validado en 2 SO con y sin ZIP DENUE | **96 / 100** |

---

## 5. Evaluación de Calidad de Datos (Capa Oro) — ISO/IEC 25012

| Característica ISO/IEC 25012 | Dimensión | Medición sobre las 5 Tablas de Capa Oro | Estado |
| :--- | :---: | :--- | :---: |
| **Exactitud** | Inherente | Equivalencia `11/11` tablas (`max_diff = 0.0`) y auditoría muestral contra Bronce (`20/20 = 100 %`). | **100 %** |
| **Completitud** | Inherente | 0 % nulos no justificados en las 5 tablas Oro (en `matriz_mensual_macro`, los 118 meses previos a 1991 en FIX están explícitamente señalizados con `tc_disponible = False`). Completitud efectiva de variables activas: **100 %** (global con FIX histórico: **99.46 %** > umbral 95 %). | **99.5 %** |
| **Consistencia** | Inherente | Conciliación contable exacta (`104,653 = 11,650 + 93,003` y `42,073 = 4,504 + 37,569`, discrepancia `0`) y 0 violaciones Pandera. | **100 %** |
| **Credibilidad** | Inherente | 100 % fuentes oficiales mexicanas verificadas literalmente (`INEGI`, `Banxico`), con distinción explícita entre hechos e hipótesis. | **100 %** |
| **Actualidad** | Inherente | Series INPC hasta `2026-10`, FIX diario hasta `2026-11-23`, DENUE `05/2026`, Marco Dic. 2025; captura semanal en CI. | **98 %** |
| **Trazabilidad** | Dep. Sistema | 9 columnas de linaje + `tabla_linaje.parquet` (`19,250` registros) + `manifiesto_bronce.parquet` (`22` archivos SHA-256). | **100 %** |
| **Confidencialidad** | Dep. Sistema | 29 campos personales eliminados en Plata; 0 coordenadas individuales en Oro y Zenodo. | **100 %** |
| **Portabilidad / Accesibilidad** | Dep. Sistema | Publicado en Zenodo (`v1.0.1`, DOI `10.5281/zenodo.24660077`) en Parquet + CSV UTF-8 con `SHA256SUMS.txt` (15/15 OK). | **100 %** |
