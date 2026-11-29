# Diccionario de Datos — Trusted Data Lab (v1.0.1)

Este diccionario describe las **5 tablas agregadas de capa Oro** incluidas en este conjunto de datos (disponibles en formatos CSV UTF-8 y Apache Parquet). Ninguna tabla contiene datos personales ni coordenadas de establecimientos individuales.

---

## 1. Atribución de Fuentes y Avisos Metodológicos

* **INEGI:** Instituto Nacional de Estadística y Geografía (INEGI), https://www.inegi.org.mx — conforme a sus **Términos de Libre Uso** (https://www.inegi.org.mx/inegi/terminos.html).
* **Banco de México:** **Fuente: Banco de México, Sistema de Información Económica (SIE), https://www.banxico.org.mx** — conforme a su salvedad y políticas de uso (https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html).
* **Serie `SP74625` (atribución conjunta):** Distribuida por el Sistema de Información Económica (SIE) del Banco de México, con el INPC y sus componentes elaborados por el INEGI.
* **Avisos obligatorios:** Los datos aquí contenidos **están modificados** respecto a las fuentes originales, **pueden diferir de la información definitiva** publicada por las instituciones y **el Banco de México no responde por discrepancias ni por su uso por terceros**. Todos los índices de precios son de **cobertura nacional y de precios al consumidor** (base `2018=100`).

---

## 2. Columnas Comunes de Linaje (presentes en las 5 tablas)

| Columna | Tipo | Descripción |
| :--- | :---: | :--- |
| `id_registro` | `STRING` | Identificador determinista único de la fila (p. ej. `oro:matriz_mensual_macro:2026-09-01`). |
| `fuente` | `STRING` | Institución(es) fuente de la fila (`INEGI`, `Banxico+INEGI`, `INEGI_DENUE+INEGI_MarcoGeo`). |
| `archivos_origen_bronce` | `STRING` | Nombre(s) del/los archivo(s) de captura cruda de origen separados por `;`. |
| `fecha_ingesta` | `STRING` | Marca temporal ISO-8601 UTC más reciente de la captura cruda. |
| `n_registros_origen` | `INT64` | Número exacto de observaciones crudas agregadas en la fila. |
| `fecha_min_origen` / `fecha_max_origen` | `STRING` | Rango temporal mínimo y máximo de los registros de origen. |
| `hash_captura` | `STRING` | Digest SHA-256 de la captura de origen o hash compuesto determinista. |
| `run_id` | `STRING` | Identificador de la ejecución del pipeline que generó el archivo. |

---

## 3. `matriz_mensual_macro` (538 filas × 41 columnas · `1982-01` a `2026-10`)

Incluye 32 columnas analíticas más las 9 columnas comunes de linaje.

| Columna | Tipo | Unidad | Descripción y Fuente |
| :--- | :---: | :--- | :--- |
| `fecha` | `DATETIME` | `YYYY-MM-01` | Fecha de corte mensual estandarizada. |
| `inpc_general` | `FLOAT64` | Base 2018=100 | INEGI clave `910392` (*Índice general*, nacional, precios al consumidor). |
| `inpc_mercancias` | `FLOAT64` | Base 2018=100 | INEGI clave `910394` (*Mercancías*, nacional, precios al consumidor). |
| `inpc_servicios` | `FLOAT64` | Base 2018=100 | INEGI clave `910395` (*Servicios*, nacional, precios al consumidor). |
| `inpc_agropecuarios` | `FLOAT64` | Base 2018=100 | INEGI clave `910397` (*Agropecuarios*, nacional, precios al consumidor). |
| `inpc_subyacente_banxico` | `FLOAT64` | Base 2018=100 | Clave `SP74625` (*Subíndice subyacente del INPC*, nacional, precios al consumidor): distribuida por el SIE del Banco de México, con el INPC y sus componentes elaborados por el INEGI. |
| `var_pct_general`, `var_pct_mercancias`, `var_pct_servicios`, `var_pct_agropecuarios` | `FLOAT64` | Porcentaje (%) | Variación mensual $\Delta\% = (I_t / I_{t-1} - 1) \times 100$ de los índices del INEGI. |
| `var_pct_subyacente_banxico` | `FLOAT64` | Porcentaje (%) | Variación mensual porcentual de `SP74625`. |
| `z_general`, `z_mercancias`, `z_servicios`, `z_agropecuarios`, `z_subyacente_banxico` | `FLOAT64` | Adimensional | Estandarización Z-score sobre el periodo completo (`1982-01` a `2026-10`). Se recalcula al incorporar nuevos meses; en etapas de modelado debe ajustarse solo con datos de entrenamiento. |
| `lag1_var_mercancias`, `lag3_var_mercancias`, `lag1_var_agropecuarios`, `lag3_var_agropecuarios` | `FLOAT64` | Porcentaje (%) | Rezagos a 1 y 3 meses de las variaciones mensuales sectoriales. |
| `tipo_cambio_fix_promedio` | `FLOAT64` | MXN / USD | Promedio mensual de cotizaciones diarias hábiles de `SF43718` (SIE del Banco de México). Nulo sin imputar de `1982-01` a `1991-10`. |
| `tipo_cambio_fix_cierre` | `FLOAT64` | MXN / USD | Última cotización hábil del mes de `SF43718` (SIE del Banco de México). Nulo sin imputar de `1982-01` a `1991-10`. |
| `var_pct_tc_promedio` | `FLOAT64` | Porcentaje (%) | Variación porcentual mensual del tipo de cambio FIX promedio. |
| `lag1_var_tc_promedio` | `FLOAT64` | Porcentaje (%) | Rezago a 1 mes de la variación mensual del tipo de cambio FIX promedio. |
| `z_tc_promedio` | `FLOAT64` | Adimensional | Estandarización Z-score del tipo de cambio FIX promedio. |
| `tc_disponible` | `BOOLEAN` | `True` / `False` | `False` de `1982-01` a `1991-10` (antes del inicio de `SF43718`); `True` desde `1991-11`. |
| `año`, `mes` | `INT` | Entero | Año y mes cronológicos (`1` a `12`). |
| `trimestre`, `semestre` | `STRING` | Categórico | Trimestre (`T1`–`T4`) y semestre (`S1`–`S2`). |
| `es_temporada_calor` | `INT` | `0` o `1` | Indicador aproximado de meses cálidos en Colima (`1` para meses 4 a 8; supuesto del dominio). |
| `supuesto_ciclo_escolar` | `STRING` | Categórico | Clasificación aproximada del calendario escolar (`Clases_Regulares`, `Vacaciones_Verano`, `Vacaciones_Invierno`, `Vacaciones_Semana_Santa`; supuesto del dominio). |

---

## 4. `comparativa_sectores` (1,614 filas × 20 columnas · `1982-01` a `2026-10`)

Formato largo con los 3 subíndices sectoriales nacionales al consumidor del INEGI (`910394` Mercancías, `910395` Servicios y `910397` Agropecuarios):

* `fecha`, `cve_serie`, `sector`, `nivel_indice`, `var_mensual_pct`, `es_atipico_iqr`, `es_atipico_mad`, `es_atipico_iforest`, `z_score_nivel`, `minmax_nivel`, `año`, `mes` + las 9 columnas comunes de linaje.

---

## 5. Tablas Geoespaciales Agregadas de Colima (INEGI DENUE `05/2026` + Marco Geoestadístico Dic. 2025)

Construidas a partir de las 15 clases SCIAN de estudio (escuelas de educación básica `611111`–`611162`, abarrotes `461110`, dulcerías `461160` y helados/paletas `461170`) con áreas calculadas en `EPSG:6372` (*Mexico ITRF2008 / LCC*):

* **`densidad_comercial_escolar_municipios` (10 filas × 29 columnas):** `cve_ent`, `cve_mun`, `municipio`, `pob_total_censo2020`, `area_km2_oficial`, `area_km2_continental` (excluye Archipiélago de Revillagigedo), `n_abarrotes`, `n_dulces`, `n_escuelas_basicas`, `n_helados_paletas`, `n_comercios_total`, `n_unidades_estudio`, `comercios_por_escuela`, `dulces_helados_por_escuela`, `escuelas_por_km2_continental`, `comercios_por_km2_continental`, `escuelas_por_km2_oficial`, `comercios_por_km2_oficial`, `escuelas_por_10k_hab`, `comercios_por_10k_hab` + 9 columnas de linaje.
* **`densidad_comercial_escolar_localidad` (26 filas × 21 columnas):** `cve_ent`, `cve_mun`, `municipio`, `cve_loc`, `localidad`, conteos `n_abarrotes`, `n_dulces`, `n_escuelas_basicas`, `n_helados_paletas`, `n_comercios_total`, `n_unidades_estudio`, `comercios_por_escuela` + 9 columnas de linaje.
* **`densidad_comercial_escolar_ageb` (487 filas × 22 columnas):** `cve_ent`, `cve_mun`, `municipio`, `cve_loc`, `localidad`, `ageb`, conteos `n_abarrotes`, `n_dulces`, `n_escuelas_basicas`, `n_helados_paletas`, `n_comercios_total`, `n_unidades_estudio`, `comercios_por_escuela` + 9 columnas de linaje.
