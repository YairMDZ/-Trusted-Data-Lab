# Diccionario Consolidado de Datos — Paquete de Publicación (`publicacion/`)

Este diccionario resume las **5 tablas de Capa Oro** incluidas en `publicacion/completo/` y `publicacion/solo_inegi/`. Para el detalle exhaustivo de transformaciones y geometrías consulte [`docs/E1/diccionario_datos.md`](../docs/E1/diccionario_datos.md) y [`docs/E2/diccionario_geoespacial.md`](../docs/E2/diccionario_geoespacial.md).

---

## 1. Columnas Comunes de Linaje (presentes en las 5 tablas Oro)

| Columna | Tipo | Descripción |
| :--- | :---: | :--- |
| `id_registro` | `STRING` | Identificador determinista único de la fila (ej. `oro:matriz_mensual_macro:2026-09-01`). |
| `fuente` | `STRING` | Institución fuente (`INEGI`, `Banxico+INEGI`, `INEGI_DENUE+INEGI_MarcoGeo`). En `solo_inegi/` la matriz macro indica `INEGI`. |
| `archivos_origen_bronce` | `STRING` | Archivo(s) crudo(s) en `datos/bronce/` que originaron la fila. |
| `fecha_ingesta` | `STRING` | Timestamp ISO-8601 UTC más reciente de la ingesta cruda. |
| `n_registros_origen` | `INT64` | Número exacto de observaciones crudas agregadas en la fila. |
| `fecha_min_origen` / `fecha_max_origen` | `STRING` | Rango temporal mínimo y máximo de los registros de origen. |
| `hash_captura` | `STRING` | SHA-256 del archivo de Bronce o hash compuesto determinista. |
| `run_id` | `STRING` | Identificador de la ejecución del pipeline que generó la tabla. |

---

## 2. `matriz_mensual_macro` (538 filas · 1982-01 a 2026-10)

* **Variante `completo/`:** 41 columnas (32 analíticas + 9 linaje).
* **Variante `solo_inegi/`:** 32 columnas (23 analíticas INEGI + 9 linaje; se omiten las 9 columnas derivadas de Banxico marcadas con `[Solo completo/]`).

| Columna | Tipo | Unidad | Fuente / Nota |
| :--- | :---: | :--- | :--- |
| `fecha` | `DATETIME` | `YYYY-MM-01` | Corte mensual estandarizado. |
| `inpc_general` | `FLOAT64` | Base 2018=100 | INEGI clave literal `910392` (*Índice general*, nacional, al consumidor). |
| `inpc_mercancias` | `FLOAT64` | Base 2018=100 | INEGI clave literal `910394` (*Mercancías*, nacional, al consumidor). |
| `inpc_servicios` | `FLOAT64` | Base 2018=100 | INEGI clave literal `910395` (*Servicios*, nacional, al consumidor). |
| `inpc_agropecuarios` | `FLOAT64` | Base 2018=100 | INEGI clave literal `910397` (*Agropecuarios*, nacional, al consumidor). |
| `inpc_subyacente_banxico` | `FLOAT64` | Base 2018=100 | `[Solo completo/]` Banxico `SP74625` (*Subíndice subyacente del INPC*). |
| `var_pct_general`, `var_pct_mercancias`, `var_pct_servicios`, `var_pct_agropecuarios` | `FLOAT64` | Porcentaje (%) | Variación mensual $\Delta\% = (I_t / I_{t-1} - 1) \times 100$. |
| `var_pct_subyacente_banxico` | `FLOAT64` | Porcentaje (%) | `[Solo completo/]` Variación mensual de `SP74625`. |
| `z_general`, `z_mercancias`, `z_servicios`, `z_agropecuarios` | `FLOAT64` | Adimensional | Z-score sobre serie completa. **Se recalcula al agregar meses; en etapas de modelado ajustar solo con entrenamiento.** |
| `z_subyacente_banxico` | `FLOAT64` | Adimensional | `[Solo completo/]` Z-score de `SP74625`. |
| `lag1_var_mercancias`, `lag3_var_mercancias`, `lag1_var_agropecuarios`, `lag3_var_agropecuarios` | `FLOAT64` | Porcentaje (%) | Rezagos de 1 y 3 meses de variaciones sectoriales. |
| `tipo_cambio_fix_promedio`, `tipo_cambio_fix_cierre`, `var_pct_tc_promedio`, `lag1_var_tc_promedio`, `z_tc_promedio`, `tc_disponible` | `FLOAT64` / `BOOL` | MXN/USD | `[Solo completo/]` Derivados de Banxico `SF43718` (nulos sin imputar de 1982-01 a 1991-10 con `tc_disponible=False`). |
| `año`, `mes`, `trimestre`, `semestre` | `INT` / `STRING` | Calendario | Descomposición temporal. |
| `es_temporada_calor` | `INT` | `0` o `1` | `1` en meses 4–8 (supuesto climático aproximado para Colima). |
| `supuesto_ciclo_escolar` | `STRING` | Categórico | Supuesto aproximado del dominio (`Clases_Regulares`, `Vacaciones_Verano`, `Vacaciones_Invierno`, `Vacaciones_Semana_Santa`). |

---

## 3. `comparativa_sectores` (1,614 filas × 20 columnas · 100 % INEGI)

Formato largo de los 3 subíndices sectoriales (`910394` Mercancías, `910395` Servicios, `910397` Agropecuarios) con `fecha`, `cve_serie`, `sector`, `nivel_indice`, `var_mensual_pct`, `es_atipico_iqr`, `es_atipico_mad`, `es_atipico_iforest`, `z_score_nivel`, `minmax_nivel`, `año`, `mes` + 9 columnas de linaje.

---

## 4. Tablas Geoespaciales Agregadas de Colima (100 % INEGI DENUE 05/2026 + Marco Dic. 2025)

* **`densidad_comercial_escolar_municipios`** (10 filas × 29 columnas): incluye `cve_ent`, `cve_mun`, `municipio`, `pob_total_censo2020`, `area_km2_oficial`, `area_km2_continental` (en `EPSG:6372`, excluyendo Archipiélago de Revillagigedo), conteos `n_escuelas_basicas`, `n_abarrotes`, `n_dulces`, `n_helados_paletas`, `n_comercios_total`, `n_unidades_estudio`, razones `comercios_por_escuela`, `dulces_helados_por_escuela`, densidades por $\text{km}^2$ y por 10,000 habitantes + 9 columnas de linaje.
* **`densidad_comercial_escolar_localidad`** (26 filas × 21 columnas): conteos y razones agregadas por `(cve_mun, cve_loc, localidad)` + 9 columnas de linaje.
* **`densidad_comercial_escolar_ageb`** (487 filas × 22 columnas): conteos y razones agregadas por `(cve_mun, cve_loc, ageb)` + 9 columnas de linaje.
