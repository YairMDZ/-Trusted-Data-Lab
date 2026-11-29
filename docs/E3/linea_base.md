# Medición de Línea Base — Pipeline Trusted Data Lab (Antes de Optimizar)

**Entrega:** E3 — Optimización Formal y Publicación del Dataset  
**Fecha de medición (UTC):** `2026-11-26T15:39:18Z`  
**Commit medido (worktree limpio):** `1ec2ce5` (`HEAD` tras E0, E1 y E2 con capturas automáticas integradas; incluye `denue_colima_raw_20261120_203817.zip` para ejecutar exactamente el mismo universo de entradas)  
**Datos crudos de medición:** [`docs/E3/mediciones/linea_base.json`](mediciones/linea_base.json), [`docs/E3/mediciones/perfil_linea_base.txt`](mediciones/perfil_linea_base.txt), [`docs/E3/mediciones/escenarios_falla_antes.json`](mediciones/escenarios_falla_antes.json)

---

## 1. Especificaciones de la Máquina y Metodología

| Parámetro | Valor |
| :--- | :--- |
| **Sistema Operativo** | Windows 11 (`Windows-11-10.0.26200-SP0`) |
| **Procesador** | AMD64 Family 23 Model 104 Stepping 1 (6 núcleos físicos / 12 lógicos) |
| **Memoria RAM Total** | 15.31 GB |
| **Intérprete Python** | Python 3.12.9 |
| **Corridas cronometradas** | 5 corridas independientes en subprocesos limpios (`src/pipeline/benchmark.py`) |
| **Reloj de medición** | `time.perf_counter()` (monotónico de alta resolución) |
| **Medición de memoria pico** | `psutil.Process().memory_info().peak_wset` (Working Set pico del SO; **sí incluye** memoria nativa C/NumPy/PyArrow/GDAL/Shapely) |

---

## 2. Tiempos de Ejecución y Memoria Pico (5 Corridas)

### A. Resumen Global del Pipeline (`src/pipeline/run.py`)

| Métrica | Mediana | Rango (Mín – Máx) | Media |
| :--- | :---: | :---: | :---: |
| **Tiempo total de ejecución (s)** | **42.42 s** | `36.22 – 61.04 s` | 45.17 s |
| **Memoria pico nativa `peak_wset` (MB)** | **787.58 MB** | `757.51 – 789.84 MB` | 781.95 MB |

### B. Desglose por Etapa

| Etapa del Pipeline | Mediana (s) | Rango (Mín – Máx) | Media (s) | % sobre Mediana Total |
| :--- | :---: | :---: | :---: | :---: |
| **Linaje y Auditoría (`linaje`)** | **17.90 s** | `15.26 – 27.01 s` | 19.78 s | **42.2 %** |
| **Geoespacial DENUE + Marco (`geoespacial`)** | **7.75 s** | `7.39 – 14.36 s` | 9.86 s | **18.3 %** |
| **Limpieza: Atípicos y Faltantes (`limpieza`)** | **4.08 s** | `3.49 – 7.68 s` | 5.10 s | **9.6 %** |
| ↳ *Subetapa: Atípicos (`limpieza_atipicos`)* | *3.30 s* | *2.85 – 6.45 s* | *4.21 s* | *7.8 %* |
| ↳ *Subetapa: Faltantes (`limpieza_faltantes`)* | *0.79 s* | *0.62 – 1.23 s* | *0.89 s* | *1.9 %* |
| **Integración Bronce → Plata (`integracion`)** | **1.89 s** | `1.71 – 3.25 s` | 2.35 s | **4.4 %** |
| **Puerta de Calidad Pandera (`calidad`)** | **1.02 s** | `0.78 – 1.46 s` | 1.13 s | **2.4 %** |
| **Transformación y Normalización (`transformacion`)** | **0.29 s** | `0.26 – 0.59 s` | 0.38 s | **0.7 %** |
| **Reducción y Capa Oro (`reduccion_oro`)** | **0.16 s** | `0.13 – 0.26 s` | 0.18 s | **0.4 %** |
| *Arranque e importaciones (`pandas`, `geopandas`, `sklearn`, `matplotlib`)* | *~9.3 s* | *—* | *—* | *~22.0 %* |

---

## 3. Perfilado (`cProfile`) — Cuellos de Botella Reales

El perfil completo (54,922,682 llamadas en 84.00 s con sobrecarga de instrumentación, disponible en [`perfil_linea_base.txt`](mediciones/perfil_linea_base.txt)) identificó cuatro cuellos de botella concretos:

1. **Doble ejecución de `verificar_muestra_linaje()` (`24.16 s` acumulados, `ncalls=2`):**
   - `construir_linaje_completo()` llama a `generar_documentacion_linaje()`, que invoca `verificar_muestra_linaje()`. Acto seguido, `run.py` vuelve a llamar a `verificar_muestra_linaje()` de forma redundante.
   - En cada llamada, `_cargar_indice_crudo_bronce()` (`23.25 s` en 2 llamadas) abre y lee los 16 JSON + el ZIP completo de DENUE (42 columnas) y construye un diccionario con **106,676 llamadas a `DataFrame.iterrows()`** (`17.98 s` solo en `iterrows` + `16.62 s` en `Series.__init__`).
2. **Lectura completa y bucles en `plata_geo.py` (`15.11 s` en `construir_plata_geoespacial`, `9.18 s` en `leer_capturas_denue_bronce`):**
   - Lee las 42 columnas del CSV interno del DENUE para descartar 29 de inmediato, además de realizar `75,141` llamadas a `pd.to_numeric()` y `44` llamadas a `to_dict()` (`8.56 s`).
3. **Iteración fila a fila en `linaje.py` (`_enriquecer_oro_geo`: `4.89 s`, construcción de `tabla_linaje`):**
   - Usa `iterrows()` sobre 19,245 filas en lugar de extracción vectorizada (`itertuples` / `zip` / `groupby`).
4. **Renderizado de texto Matplotlib (`12.78 s` acumulados en `get_window_extent` / `get_text_width_height_descent`):**
   - Al generar las 6 figuras PNG en cada corrida con `tight_layout` y `bbox_inches="tight"`.

---

## 4. Tamaño de Salidas y del Repositorio

| Carpeta / Artefacto | Tamaño (bytes) | Tamaño (MB) | Participación |
| :--- | :---: | :---: | :---: |
| `datos/cuarentena/` (CSV + Parquet) | 75,127,329 | **71.65 MB** | 79.4 % |
| `datos/plata/` (CSV + Parquet + GeoJSON) | 9,461,161 | **9.02 MB** | 10.0 % |
| `datos/linaje/` (CSV + Parquet) | 6,545,792 | **6.24 MB** | 6.9 % |
| `datos/oro/` (CSV + Parquet) | 1,456,159 | **1.39 MB** | 1.5 % |
| `docs/E1/figuras/` + `docs/E2/figuras/` | 2,042,875 | **1.95 MB** | 2.2 % |
| **Total salidas del pipeline** | **94,633,316** | **90.25 MB** | **100.0 %** |
| **Repositorio completo (con `.git`)** | — | **141.21 MB** | *(solo `.git`: 31.97 MB; working tree: 109.23 MB)* |

> **Observación sobre cuarentena:** El 79.4 % del tamaño de salida (71.65 MB) corresponde a `datos/cuarentena/` debido a la duplicación histórica de las 16 capturas JSON en CSV y Parquet (`cuarentena_integracion` y `cuarentena_total`). Por regla de E3, la semántica y contenido de la cuarentena **no se modifican ni compactan**; se incluirá la propuesta de compactación en el reporte de optimización sin aplicarla.

---

## 5. Métricas de Errores, Pruebas y Reproducibilidad ("Antes")

* **(a) Excepciones y advertencias en corridas normales:** `0` advertencias (`WARNING`), `0` errores (`ERROR`) y `0` excepciones en las 5 corridas. *(La línea base de errores en flujo normal ya era 0; no se fabricará una reducción artificial).*
* **(b) Pruebas unitarias (`pytest -v tests/`):** `28 passed, 0 failed` (100 % aprobadas).
* **(c) Reproducibilidad (2 corridas consecutivas):** **10 / 10 tablas Parquet idénticas (`todas_identicas: true`)** al comparar contenido analítico (excluyendo `run_id` y `fecha_hora_validacion`).

### (d) Batería de 6 Escenarios de Falla Simulados ("Antes")

| # | Escenario Simulado | Comportamiento "Antes" | Detalle Observado |
| :-: | :--- | :--- | :--- |
| 1 | **JSON corrupto en Bronce** | **Se cae (error críptico)** | Registra `ERROR` al abrir JSON, queda con 0 filas y truena con `KeyError: 'fecha'` |
| 2 | **Archivo de Bronce faltante (carpeta vacía)** | **Se cae (error críptico)** | Queda con 0 filas y truena con `KeyError: 'fecha'` en vez de `FileNotFoundError` |
| 3 | **Columna ausente en Puerta de Calidad** | **Continúa (falso positivo)** | Pandera detecta columna ausente con `index=None`; `validar_y_segregar` no segrega ni falla (`OK=1, Cuarentena=0`) |
| 4 | **Token ausente (sonda DENUE)** | **Continúa (controlado)** | Omite la sonda cortés con `estado="omitida_sin_token"` |
| 5 | **Timeout simulado en API/Descarga** | **Se cae (controlado)** | Lanza `RuntimeError` descriptivo sin reintentos agresivos |
| 6 | **Valor no numérico inesperado (`ERR_999`)** | **Envía a cuarentena** | Aislado con regla `error_conversion_numerica` (`Plata=1, Cuarentena=1`) |
