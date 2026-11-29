# Ficha Técnica de Entrega — E3: Optimización Formal y Publicación del Dataset

**Repositorio:** Trusted Data Lab (Observatorio de Datos — Comercio Minorista en Puestos Escolares, Colima)  
**Estado de entregas previas:** E0 (`e0`), E1 (`e1`) y E2 (`e2`) entregadas  
**Fecha de corte:** 2026-11-26  
**Nota:** No se ha creado el tag `e3` ni se ha hecho `push` (pendiente de revisión y decisión del estudiante).

---

## 1. Objetivo de la Entrega E3

1. **Optimizar formalmente el pipeline Medallion (`src/pipeline/run.py`)** guiado exclusivamente por perfilado real (`cProfile`), documentando una comparativa cuantitativa reproducible de **antes vs. después** (5 corridas cada una) en tiempo total y por etapa, memoria pico nativa (`psutil.peak_wset`), robustez ante fallas simuladas y equivalencia exacta de resultados.
2. **Preparar el paquete publicable del dataset curado de Capa Oro** (`publicacion/`) con licencia abierta, sumas SHA-256, diccionario consolidado, `CITATION.cff`, variante sin Banxico y un **Datasheet for Datasets** completo siguiendo la estructura de Gebru et al. (2021).

---

## 2. Tabla de Entregables

| Fase | Entregable | Ruta en el Repositorio | Estado Real | Evidencia / Detalle |
| :---: | :--- | :--- | :---: | :--- |
| **F1** | Reporte de línea base ("antes") | [`docs/E3/linea_base.md`](linea_base.md) | **Listo** | Medición sobre `git worktree` limpio de `1ec2ce5`: mediana `42.42 s`, pico RAM `787.58 MB`, 0 errores en corrida normal, reproducibilidad 10/10, perfil `cProfile` y 6 escenarios de falla. |
| **F1** | Datos crudos de mediciones y perfil | [`docs/E3/mediciones/`](mediciones/) | **Listo** | `linea_base.json`, `perfil_linea_base.txt`, `escenarios_falla_antes.json`, `ablacion_opt1..3.json`, `despues.json`, `perfil_despues.txt`, `escenarios_falla_despues.json`. |
| **F1–F3** | Harness de benchmark y equivalencia | [`src/pipeline/benchmark.py`](../../src/pipeline/benchmark.py) y [`src/pipeline/equivalencia.py`](../../src/pipeline/equivalencia.py) | **Listo** | Subprocesos aislados con `time.perf_counter()`, `psutil.peak_wset`, `cProfile` y verificación de equivalencia de 11 tablas Parquet (`atol=1e-9`). |
| **F2** | Optimizaciones guiadas por perfil y robustez | [`src/pipeline/linaje.py`](../../src/pipeline/linaje.py), [`src/pipeline/run.py`](../../src/pipeline/run.py), [`src/denue/plata_geo.py`](../../src/denue/plata_geo.py), [`src/pipeline/integracion.py`](../../src/pipeline/integracion.py), [`src/pipeline/calidad.py`](../../src/pipeline/calidad.py) | **Listo** | Eliminación de doble auditoría de linaje, lectura selectiva `usecols`, vectorización completa, agrupación $O(N)$ de AGEBs, caché de manifiesto y corrección de 3 fallas de robustez. |
| **F3** | Reporte comparativo Antes vs. Después | [`docs/E3/optimizacion.md`](optimizacion.md) | **Listo** | Tablas Antes/Después (`-57.0 %` tiempo, `-15.8 %` RAM; errores en corrida normal: 0 antes y 0 después; escenarios de falla simulados manejados: 3/6 antes y 6/6 después), ablación paso a paso, propuesta no aplicada de compactación de cuarentena y limitaciones. |
| **F3** | Gráficas comparativas | [`docs/E3/figuras/comparativa_tiempos_etapas.png`](figuras/comparativa_tiempos_etapas.png) y [`docs/E3/figuras/comparativa_ablacion_tiempo_memoria.png`](figuras/comparativa_ablacion_tiempo_memoria.png) | **Listo** | Gráficas de barras con unidades y etiquetas legibles por etapa y por paso de ablación. |
| **F3** | Pruebas automáticas de fallas, equivalencia y rendimiento | [`tests/test_escenarios_falla.py`](../../tests/test_escenarios_falla.py) y [`tests/test_optimizacion_equivalencia.py`](../../tests/test_optimizacion_equivalencia.py) | **Listo** | **39 passed, 0 failed** en `pytest -v tests/` (28 previas + 7 escenarios de falla + 4 equivalencia/caché/margen de rendimiento; en clon limpio sin ZIP DENUE: `38 passed, 1 skipped`). |
| **F4** | Dataset curado publicado en Zenodo (v1.0.1, CC BY 4.0) | [`publicacion/_subir_zenodo/`](../../publicacion/_subir_zenodo/), [`CITATION.cff`](../../CITATION.cff) y [`src/pipeline/empaquetar_publicacion.py`](../../src/pipeline/empaquetar_publicacion.py) | **Publicado** | Publicado en Zenodo v1.0.1 bajo CC BY 4.0. **DOI v1.0.1:** [`10.5281/zenodo.24660077`](https://doi.org/10.5281/zenodo.24660077); **DOI todas las versiones:** [`10.5281/zenodo.24658772`](https://doi.org/10.5281/zenodo.24658772). 10 tablas Oro (CSV/Parquet) sin puntos individuales, 15/15 archivos verificados en `SHA256SUMS.txt`. *(Historial: v1.0.0 `10.5281/zenodo.24658773` tuvo documentación sin corregir; no usar como referencia).* |
| **F5** | Datasheet for Datasets (Gebru et al.) | [`docs/E3/datasheet.md`](datasheet.md) | **Listo** | Motivación, composición, recolección, preprocesamiento, usos recomendados/no recomendados, distribución en Zenodo (DOIs y estado legal explícito) y mantenimiento. |
| **F6** | Ficha de entrega, relatoría E3 y README | [`docs/E3/ENTREGA.md`](ENTREGA.md), [`docs/relatoria-E3.md`](../relatoria-E3.md), [`README.md`](../../README.md), [`CITATION.cff`](../../CITATION.cff), [`requirements.txt`](../../requirements.txt) | **Listo** | Relatoría PSP E3 completa, `CITATION.cff` en la raíz con DOI de v1.0.1, `README.md` actualizado con DOIs y cita del dataset publicado, y `psutil>=5.9.0` en `requirements.txt`. |

**Referencia para citar el dataset publicado:**  
> Molina Díaz, Y. A. (2026). Trusted Data Lab: Dataset Curado de Precios al Consumidor (INPC), Tipo de Cambio FIX y Densidad Comercial Escolar en Colima (v1.0.1) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.24660077

---

## 3. Cómo Reproducir las Mediciones y el Empaquetado

```powershell
# 1. Instalar dependencias (incluye psutil para memoria nativa peak_wset)
pip install -r requirements.txt

# 2. Reproducir 5 corridas cronometradas + perfil cProfile sobre el estado optimizado
python src/pipeline/benchmark.py --target "." --runs 5 --out "docs/E3/mediciones/despues.json" --profile "docs/E3/mediciones/perfil_despues.txt" --label "despues"

# 3. Regenerar el paquete de publicación (variantes solo_inegi y completo)
python src/pipeline/empaquetar_publicacion.py

# 4. Ejecutar toda la batería de pruebas unitarias (39 tests)
pytest -v tests/
```

---

## 4. Decisiones Técnicas Clave

1. **Equivalencia estricta sin modificar la cuarentena:** Todas las optimizaciones pasaron `src/pipeline/equivalencia.py` con `11/11` tablas idénticas (`max_abs_diff_float = 0.0`). Aunque `datos/cuarentena/` representa el 79.4 % del tamaño de salida (71.65 MB), no se compactó ni alteró su semántica; la propuesta de compactación queda documentada en [`docs/E3/optimizacion.md`](optimizacion.md).
2. **Publicación en Zenodo (v1.0.1, CC BY 4.0) con atribución a ambas instituciones:** Tras verificar la página oficial de salvedad y políticas de uso del Banco de México (`https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html`) junto con los Términos de Libre Uso del INEGI (`https://www.inegi.org.mx/inegi/terminos.html`), se publicó la variante completa en Zenodo (`v1.0.1`, DOI `10.5281/zenodo.24660077`; DOI de todas las versiones `10.5281/zenodo.24658772`) en estructura plana sin código ni puntos individuales, conservando `publicacion/solo_inegi/` localmente como alternativa 100 % INEGI.
3. **Margen de rendimiento tolerante al ruido en `pytest`:** Las pruebas de regresión de rendimiento verifican cotas conservadoras (`< 5.0 s` para manifiesto incremental y `trazar()`) en lugar de umbrales estrechos que produzcan falsos fallos por ruido del SO o runners compartidos de CI.

---

## 5. Limitaciones y Elementos No Verificados

1. **Alcance de la política del Banco de México sobre la API del SIE:** La página oficial (`https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html`) fue verificada, pero no menciona de forma explícita la API del SIE (su aplicabilidad al SIE es una interpretación, no una confirmación expresa de Banxico), y queda documentada la atribución conjunta de `SP74625` (SIE de Banxico / INPC elaborado por el INEGI).
2. **Duración real en GitHub Actions:** **`No medible localmente`**; debe consultarse directamente en la pestaña *Actions* tras hacer push.
3. **Variabilidad de las corridas (rangos) y medición en una sola máquina:** Las 5 corridas se ejecutaron en un único equipo Windows 11 y presentan dispersión apreciable por procesos del SO (**rango antes:** `36.22 – 61.04 s` y `757.51 – 789.84 MB`; **rango después:** `17.11 – 30.73 s` y `653.72 – 664.00 MB`). Por ello se reportan medianas y rangos completos, y la prueba de margen de rendimiento se omite por defecto en CI compartido.
4. **Confiabilidad medida:** Errores en corrida normal: `0` antes y `0` después; escenarios de falla simulados manejados: `3/6` antes y `6/6` después.
5. **Aplicabilidad de la LFPDPPP en redistribución de Bronce / decisión sobre versionado de `denue_colima_plata.*`:** **`Pendiente de verificación/decisión por el estudiante`** (documentado en [`docs/etica-datos.md`](../etica-datos.md); no afecta a `publicacion/` porque esta solo publica Capa Oro agregada).
