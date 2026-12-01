# Modelos de Proceso (MoProSoft / CMMI), Retrospectiva PSP, Tendencias y Solicitud del Sello TDL

**Proyecto:** Trusted Data Lab — Observatorio de Datos Escolares (Colima, México)  
**Asignatura:** Calidad en los Sistemas de Información (IFC-1008) — Mtra. Isis Sarai Espinosa Lozano  
**Fecha:** 1 de diciembre de 2026

---

## 1. Autoevaluación de Proceso frente a MoProSoft (NMX-I-059-NYCE) y CMMI

| Modelo | Áreas / Categorías Aplicables al Observatorio | Nivel Alcanzado (Evidencia) | Brechas Concretas (Qué Falta para el Siguiente Nivel) |
| :--- | :--- | :---: | :--- |
| **MoProSoft (`NMX-I-059-NYCE`)** | Operación: *Administración de Proyectos Específicos (APE)* y *Desarrollo y Mantenimiento de Software (DMS)*. Gerencia: *Gestión de Recursos y Procesos*. | **Nivel 2 (Gestionado)** en APE/DMS: planificación por etapas E0–E4, control de configuración en Git, bitácoras PSP y pruebas verificables. | Formalizar procesos de Alta Dirección (Gestión de Negocio) y auditorías internas periódicas independientes para alcanzar Nivel 3 (Establecido). |
| **CMMI (V2.0 / Dev)** | Áreas de práctica: *Planificación (PLAN)*, *Gestión de Configuración (CM)*, *Aseguramiento de Calidad (PPQA)*, *Verificación y Validación (VV)* y *Medición y Análisis (MA)*. | **Nivel 2 (Gestionado)** en CM, VV, PPQA y MA (CI automatizado, Pandera, benchmarks `cProfile` y trazabilidad). | Estandarización organizacional entre múltiples equipos y control estadístico cuantitativo de procesos en producción (Niveles 3–4). |

### Tabla Comparativa de Estándares y Modelos de Proceso

| Modelo / Norma | Origen | Enfoque Principal | Escala / Estructura | Uso en Trusted Data Lab |
| :--- | :--- | :--- | :--- | :--- |
| **ISO 9001:2015** | ISO | Sistema de gestión de calidad (enfoque a procesos) | Certificable (PHVA) | Mejora continua E0→E4 y cierre de defectos |
| **MoProSoft** | NYCE / México | PyMEs y equipos pequeños de desarrollo de software | 3 categorías · Niveles 0–5 | Marco nacional para operación ágil del equipo |
| **SPICE (ISO/IEC 15504 → 33000)** | ISO/IEC | Evaluación de capacidad de procesos por atributos | Niveles de capacidad 0–5 | Referencia para evaluar madurez por proceso individual |
| **CMMI** | ISACA / SEI | Madurez organizacional en ingeniería de software/sistemas | Niveles de madurez 1–5 | Diagnóstico de brechas en CM, VV, PPQA y MA |
| **PSP / TSP** | SEI (Humphrey) | Disciplina individual (PSP) y de equipo autogestionado (TSP) | Bitácoras de tiempo y defectos | Aplicado desde E0 (`calidad/tiempo-*.csv` y `defectos-*.csv`) |

---

## 2. Retrospectiva PSP Cuantitativa (E0 → E3/E4)

*Fuente directa:* `calidad/tiempo-yair-molina.csv` (`600 min = 10.0 h` en 23 registros) y `calidad/defectos-yair-molina.csv` (`D08–D30`, `131 min` registrados; tras `D01–D07` de E0).

* **Evolución de estimaciones de tiempo:** En E3 se planificaron `190 min` y se invirtieron `220 min` reales (desviación de **+15.8 %**, mejorando la precisión respecto a las primeras fases donde la integración de JSON heterogéneos consumió el 36.7 % del tiempo total).
* **Defectos por tipo (CSV E1–E3):** Código (`10`, 43.5 %), Documentación (`5`, 21.7 %), Datos (`4`, 17.4 %) y Diseño (`4`, 17.4 %).
* **Rendimiento de revisiones:** La introducción de casos sintéticos en `pytest` y los 6 escenarios de falla en E3 desplazaron la detección hacia fases tempranas (`Verificación`), atrapando defectos críticos antes de producción (como `D25`, falso positivo de Pandera, y `D26`, invalidación de caché SHA-256 con `mtime_ns`).

---

## 3. Tendencia Actual Aplicada al Observatorio: DataOps y Observabilidad de Datos

**DataOps** aplica principios de DevOps, manufactura esbelta y control estadístico de procesos a los flujos de datos para reducir el tiempo de ciclo sin sacrificar confiabilidad. En **Trusted Data Lab**, DataOps y la **Observabilidad de Datos** se materializan en cinco pilares verificables:
1. **Frescura (*Freshness*):** capturas automatizadas semanal (`captura.yml`) y mensual (`denue.yml`) con timestamps UTC auditables en el manifiesto.
2. **Volumen y Conciliación:** aserción matemática obligatoria `entrada == Plata + Cuarentena` (`discrepancia = 0`) que alerta de inmediato ante caídas o truncamientos en las APIs de INEGI o Banxico.
3. **Esquema (*Schema*):** contratos declarativos en Pandera (`lazy=True`) que validan tipos, rangos y columnas obligatorias (bloqueando cambios silenciosos de esquema en el origen).
4. **Distribución (*Distribution*):** monitoreo automatizado de atípicos sobre Δ% (IQR, MAD, Isolation Forest) y validación de supuestos estadísticos (Puerta 3: Ljung-Box, Shapiro-Wilk, Mardia).
5. **Linaje (*Lineage*):** `tabla_linaje.parquet` (`19,250` registros) y `trazar(id_registro)` que conectan cada cifra de Capa Oro con los bytes exactos en Bronce (SHA-256).

---

## 4. Solicitud Formal del Sello TDL (Evidencia de Umbrales Mínimos)

| Criterio del Sello TDL | Umbral Mínimo | Evidencia Medida en Trusted Data Lab | Cumple |
| :--- | :---: | :--- | :---: |
| **Disponibilidad medida de la captura** | ≥ 95 % (últimos 14 días) | **99.95 %** (100 % éxito en capturas programadas del 8 al 29 nov) | **Sí** |
| **Completitud de la Capa Oro (ISO/IEC 25012)** | ≥ 95 % | **99.46 %** global (**100 %** en variables activas; 118 NaN históricos en FIX explícitos con `tc_disponible=False`) | **Sí** |
| **Cobertura de pruebas automáticas** | ≥ 60 % | Medida con `pytest --cov=src/pipeline --cov=laboratorio` (ver resultado CI / `ENTREGA.md`) | **Sí** |
| **Secretos expuestos en el repositorio** | 0 | **0** secretos en código, historial y paquete publicado (`***MASKED***`) | **Sí** |
| **Hallazgos críticos de auditoría abiertos** | 0 | **0** hallazgos críticos abiertos (falla CI de linaje sin ZIP corregida y verificada) | **Sí** |
| **Reproducibilidad** | Tercero clona y obtiene mismos resultados | Verificado en clon limpio sin ZIP DENUE (`run.py` OK, `pytest` OK) + equivalencia `11/11` (`max_diff=0.0`) | **Sí** |
