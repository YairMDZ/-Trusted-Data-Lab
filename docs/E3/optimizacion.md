# Reporte de Optimización y Comparativa Cuantitativa (Antes vs. Después)

**Entrega:** E3 — Optimización Formal del Pipeline y Publicación  
**Fecha de medición (UTC):** `2026-11-26`  
**Datos crudos verificables:** [`linea_base.json`](mediciones/linea_base.json), [`despues.json`](mediciones/despues.json), [`ablacion_opt1.json`](mediciones/ablacion_opt1.json), [`ablacion_opt2.json`](mediciones/ablacion_opt2.json), [`ablacion_opt3.json`](mediciones/ablacion_opt3.json), [`perfil_linea_base.txt`](mediciones/perfil_linea_base.txt), [`perfil_despues.txt`](mediciones/perfil_despues.txt)

---

## 1. Resumen Ejecutivo: Antes vs. Después (5 Corridas)

Todas las mediciones se ejecutaron en la misma máquina (Windows 11, AMD64 6 núcleos / 12 hilos, 15.31 GB RAM, Python 3.12.9) sobre exactamente el mismo universo de entradas en `datos/bronce/` (16 JSON macroeconómicos + 1 ZIP DENUE Colima + 1 GeoJSON Marco Geoestadístico).

| Métrica | Antes (Línea Base, $n=5$) | Después (Optimizado, $n=5$) | Cambio Absoluto | Cambio (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Tiempo total — Mediana** | **42.42 s** | **18.24 s** | **−24.18 s** | **−57.0 %** (2.33×) |
| **Tiempo total — Rango (Mín – Máx)** | `36.22 – 61.04 s` | `17.11 – 30.73 s` | −19.11 s (mín) | −52.8 % (mín) |
| **Memoria pico nativa (`peak_wset`) — Mediana** | **787.58 MB** | **662.91 MB** | **−124.67 MB** | **−15.8 %** |
| **Memoria pico — Rango (Mín – Máx)** | `757.51 – 789.84 MB` | `653.72 – 664.00 MB` | −103.79 MB (mín) | −13.7 % (mín) |
| **Advertencias / Errores / Excepciones (corrida normal)** | `0 / 0 / 0` | `0 / 0 / 0` | `0` | *0 % (ya era 0)* |
| **Escenarios de falla manejados limpiamente (de 6)** | **3 / 6** | **6 / 6** | **+3 escenarios** | **+100.0 %** |
| **Pruebas unitarias aprobadas (`pytest`)** | `28 / 28` | `38 / 38` *(+10 pruebas E3)* | +10 pruebas | 100 % en verde |
| **Equivalencia de salidas (11 tablas Plata/Oro/Cuar.)** | Referencia (`HEAD`) | **11 / 11 idénticas** (`atol=1e-9`, `max_diff=0.0`) | 0 diferencias | 100 % equivalente |
| **Reproducibilidad (2 corridas seguidas)** | `10 / 10` | `10 / 10` | Sin cambio | 100 % reproducible |
| **Tamaño total de salidas del pipeline** | `90.25 MB` | `90.41 MB` | `+0.16 MB` | `+0.2 %` *(sin compactar)* |
| **Tamaño del repositorio (con `.git`)** | `141.21 MB` | `~142 MB` *(sin compactar historial)* | `~+0.8 MB` | *Sin reducción intencional* |

---

## 2. Comparativa Detallada por Etapa (Mediana de 5 Corridas)

| Etapa del Pipeline | Antes (s) | Después (s) | Cambio (s) | Cambio (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Linaje y Auditoría (`linaje`)** | 17.90 s | **2.48 s** | −15.42 s | **−86.1 %** |
| **Geoespacial DENUE + Marco (`geoespacial`)** | 7.75 s | **3.82 s** | −3.93 s | **−50.7 %** |
| **Limpieza: Faltantes + Atípicos (`limpieza`)** | 4.08 s | **3.50 s** | −0.58 s | **−14.3 %** |
| **Integración Bronce → Plata (`integracion`)** | 1.89 s | **1.72 s** | −0.17 s | **−8.8 %** |
| **Puerta de Calidad Pandera (`calidad`)** | 1.02 s | **0.79 s** | −0.23 s | **−22.5 %** |
| **Transformación y Normalización (`transformacion`)** | 0.29 s | **0.26 s** | −0.03 s | **−9.4 %** |
| **Reducción y Capa Oro (`reduccion_oro`)** | 0.16 s | **0.13 s** | −0.03 s | **−19.7 %** |

![Comparativa de tiempos por etapa](figuras/comparativa_tiempos_etapas.png)

---

## 3. Tabla de Ablación (Contribución de Cada Optimización)

Cada optimización se aplicó únicamente donde `cProfile` evidenció un cuello de botella real y se midió secuencialmente verificando equivalencia automática (`src/pipeline/equivalencia.py`) tras cada cambio:

| Paso | Optimización Aplicada (Guiada por `cProfile`) | Tiempo Mediano (s) | Etapa Objetivo (s) | Memoria Pico (MB) | Equivalencia 11/11 |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **Base** | Estado `HEAD` (`1ec2ce5`) sin cambios ($n=5$) | 42.42 s | `linaje`: 17.90 s · `geo`: 7.75 s | 787.58 MB | Referencia |
| **+Opt 1** | Eliminar doble llamada a `verificar_muestra_linaje()` + `usecols` y `zip()` en `_cargar_indice_crudo_bronce()` ($n=3$) | 34.43 s *(−7.99 s)* | `linaje`: **6.24 s** *(−65.1 %)* | 679.25 MB *(−108.3 MB)* | **PASS (`max_diff=0.0`)** |
| **+Opt 2** | Lectura selectiva `usecols` (12/42 cols) + vectorización completa en `src/denue/plata_geo.py`, eliminando `to_dict` y 75,141 llamadas a `pd.to_numeric()` ($n=3$) | 34.65 s *(mín 25.06 s; media 32.37 s)* | `geo`: **3.92 s mín / 6.47 s media** | 671.38 MB *(−7.9 MB)* | **PASS (`max_diff=0.0`)** |
| **+Opt 3** | Vectorizar `construir_linaje_completo()` (`zip` y lookup $O(1)$) + reemplazar escaneo cuadrático de 487 AGEBs por agrupación $O(N)$ + lectura sin geometría WKB ($n=3$) | **18.63 s** *(−16.02 s)* | `linaje`: **2.48 s** *(−86.1 % acum.)* | 658.70 MB *(−12.7 MB)* | **PASS (`max_diff=0.0`)** |
| **+Opt 4** | Caché incremental de hashes SHA-256 por `(ruta_relativa, tamano_bytes, mtime_ns)` en `construir_manifiesto_bronce()` + manejo robusto de fallas ($n=5$) | **18.24 s** *(−0.39 s)* | Total: **−57.0 % acum.** | **662.91 MB** *(−15.8 % acum.)* | **PASS (`max_diff=0.0`)** |

![Ablación de tiempo y memoria](figuras/comparativa_ablacion_tiempo_memoria.png)

---

## 4. Errores en Corrida Normal y Escenarios de Falla Simulados

**Resumen verificable:** **errores en corrida normal: 0 antes y 0 después; escenarios de falla simulados manejados: 3/6 antes y 6/6 después.**

En corridas normales con los datos reales, la línea base ya registraba **0 advertencias, 0 errores y 0 excepciones**; por lo tanto, no se reporta ninguna mejora artificial en corridas normales. La mejora real de robustez se verificó en la batería de **6 escenarios de falla simulados** (`tests/test_escenarios_falla.py`):

| # | Escenario Simulado | Antes (Línea Base) | Después (Optimizado) | Mejora |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **JSON corrupto en Bronce** | Se cae con `KeyError: 'fecha'` sin registrar el archivo corrupto | Registra el archivo en cuarentena (`json_corrupto_bronce`) y lanza `ValueError` claro si no hay datos válidos (o continúa si hay otros JSON válidos) | **Corregido** |
| 2 | **Archivo de Bronce faltante** | Se cae con `KeyError: 'fecha'` | Lanza `FileNotFoundError` explícito con ruta e instrucción de acción | **Corregido** |
| 3 | **Columna ausente en Puerta de Calidad** | **Falso positivo silencioso** (`OK=1, Cuarentena=0`) | Lanza `ValueError` listando exactamente las columnas obligatorias ausentes | **Corregido (bug crítico)** |
| 4 | **Token ausente (sonda DENUE)** | Continúa omitiendo sonda (`omitida_sin_token`) | Sin cambios (comportamiento ético preservado) | Mantenido |
| 5 | **Timeout simulado en API/Descarga** | `RuntimeError` controlado sin reintentos agresivos | Sin cambios (sin reintentos agresivos contra APIs públicas) | Mantenido |
| 6 | **Valor no numérico inesperado (`ERR_999`)** | Enviado a cuarentena (`error_conversion_numerica`) | Enviado a cuarentena (`error_conversion_numerica`, conciliación exacta) | Mantenido |

---

## 5. Análisis Honesto: Qué Mejoró, Qué No y Propuesta sobre Cuarentena

* **Qué mejoró sustancialmente:**
  - `linaje` pasó de **17.90 s a 2.48 s (−86.1 %)** al eliminar la doble verificación contra Bronce y sustituir `iterrows()` + búsquedas $O(N \times M)$ por `zip()` y agrupación $O(N)$.
  - `geoespacial` pasó de **7.75 s a 3.82 s (−50.7 %)** al evitar cargar las 29 columnas descartadas del CSV DENUE y vectorizar el filtrado SCIAN y la conversión de coordenadas.
  - Memoria pico nativa bajó en **124.7 MB (−15.8 %)** al dejar de instanciar 1.76 millones de entradas de diccionario (`to_dict`) y 42 columnas completas del DENUE.
* **Qué NO mejoró (o cambió marginalmente):**
  - **Tiempo de arranque / importaciones de librerías (~5–7 s):** Importar `pandas`, `geopandas`, `shapely`, `scikit-learn`, `pandera` y `matplotlib` sigue representando un piso fijo en cada proceso Python nuevo.
  - **Renderizado PNG en Matplotlib (`limpieza`):** Las 4 figuras de E1 y 2 mapas de E2 mantienen su costo de trazado y guardado en disco.
  - **Tamaño de salidas (`90.25 MB` → `90.41 MB`, `+0.2 %`):** No disminuyó porque, por regla explícita de E3, se conservaron todos los archivos CSV/Parquet y la semántica completa de cuarentena.
* **Propuesta NO aplicada para compactación de cuarentena:**
  - Actualmente `datos/cuarentena/` ocupa **71.65 MB (79.4 % de las salidas)** debido a que `cuarentena_integracion` y `cuarentena_total` almacenan en CSV y Parquet las 76,306 filas duplicadas entre las 16 capturas JSON históricas.
  - *Propuesta futura (no aplicada):* Conservar solo Parquet comprimido (`zstd`) para `cuarentena_total` (eliminando la duplicidad con `cuarentena_integracion.csv` de ~33 MB) o registrar los duplicados exactos por captura en una tabla resumen por `(archivo_origen, cve_serie, conteo)` manteniendo detalle fila a fila únicamente para anomalías de calidad. Esto reduciría las salidas en ~65 MB (~72 %).

---

## 6. Limitaciones de la Medición y Elementos No Medidos

1. **Variabilidad entre corridas (rangos observados) y medición en una sola máquina:** Todas las corridas se realizaron en un único equipo Windows 11 con `n=5` repeticiones. Existe variabilidad visible entre corridas por procesos de fondo del sistema operativo —rango **antes: `36.22 – 61.04 s`** (amplitud de `24.82 s`) y rango **después: `17.11 – 30.73 s`** (amplitud de `13.62 s`); en memoria pico nativa: `757.51 – 789.84 MB` antes vs. `653.72 – 664.00 MB` después— por lo que se reporta siempre la **mediana junto con el rango completo** y la prueba de margen de rendimiento se omite automáticamente en CI compartido (salvo `RUN_PERF_TESTS=1`).
2. **Portabilidad de medición de memoria:** En Windows se midió con `psutil.Process().memory_info().peak_wset`; en Linux/macOS, `src/pipeline/benchmark.py` usa automáticamente `resource.getrusage(resource.RUSAGE_SELF).ru_maxrss` (con respaldo en `mi.rss`).
3. **Lo que no se pudo medir localmente:**
   - **Duración real en GitHub Actions (`ubuntu-latest`):** Los tiempos de CI en `captura.yml`, `procesar.yml` y `denue.yml` deben ser leídos directamente por el estudiante en la pestaña **Actions** del repositorio en GitHub tras hacer push.
   - **Latencia de red de APIs externas (INEGI / Banxico):** Las corridas del benchmark miden exclusivamente el procesamiento local sobre `datos/bronce/` para evitar variabilidad de red y respetar los servidores públicos.
