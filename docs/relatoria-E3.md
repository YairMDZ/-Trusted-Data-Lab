# Relatoría PSP — Entrega E3: Optimización Formal del Pipeline y Publicación del Dataset

**Proyecto:** Observatorio de Datos — Comercio Minorista en Puestos Escolares (Colima, México)  
**Asignatura:** Ingeniería de Datos (ATD-2602) | 7mo Semestre, Periodo Ago–Dic 2026  
**Estudiante:** Yair Alejandro Molina Díaz (No. Control: 23460519)  
**Institución:** Tecnológico Nacional de México — Instituto Tecnológico de Colima  
**Docente:** Prof. Armando Román Gallardo Heredia  
**Fecha:** 26–29 de noviembre de 2026  
**Estado:** *Relatoría completa — lista para revisión e integración con `calidad/tiempo-yair-molina.csv` y `calidad/defectos-yair-molina.csv`.*

---

## Sección A. Registro y Análisis de Tiempos (PSP)

*Referencia de bitácora PSP del estudiante: `calidad/tiempo-yair-molina.csv` (tiempos reconstruidos y fundamentados en la ejecución real de las 6 fases de E3).*

| Fase de la Entrega E3 | Tiempo Planificado (min) | Tiempo Real (min) | Desviación (min) | Observaciones |
| :--- | :---: | :---: | :---: | :--- |
| Fase 1: Línea base (`git worktree`, 5 corridas + `cProfile` + 6 escenarios de falla) | 40 | 55 | +15 | Requirió dos bloques de 5 corridas por ajuste de `root_logger` a `INFO`, hash binario de `geometry` WKB y resolución de ruta absoluta para `cProfile`. Mediana base: `42.42 s` (rango `36.22–61.04 s`), RAM pico `787.58 MB`. |
| Fase 2: Optimizaciones guiadas por perfil (Opt 1–4) + robustez + tabla de ablación | 45 | 50 | +5 | Implementación incremental y medición por separado (3 corridas + equivalencia 11/11) para Opt 1 (linaje sin doble auditoría), Opt 2 (`plata_geo` vectorizado), Opt 3 (`linaje` $O(N)$ sin `iterrows`) y Opt 4 (caché de manifiesto + robustez). |
| Fase 3: Medición "después" (5 corridas + `cProfile`), gráficas, `optimizacion.md` y pruebas E3 | 30 | 35 | +5 | Mediana final: `18.24 s` (rango `17.11–30.73 s`), RAM pico `662.91 MB`. Se añadieron `test_escenarios_falla.py` y `test_optimizacion_equivalencia.py` (39 pruebas totales). |
| Fase 4: Empaquetado publicable (`publicacion/solo_inegi/` y `completo/`, SHA-256, licencias) | 25 | 25 | 0 | Generación reproducible mediante `empaquetar_publicacion.py`, verificación `20/20` de `SHA256SUMS.txt`, `CITATION.cff`, `LICENSE` y diccionario consolidado sin puntos individuales. |
| Fase 5: Redacción del Datasheet for Datasets (Gebru et al.) | 25 | 20 | −5 | Estructura de 7 secciones en `docs/E3/datasheet.md` apoyada en los metadatos y auditorías ya documentados en E1 y E2. |
| Fase 6: Documentación final (`ENTREGA.md`, `relatoria-E3.md`, `README.md`, validación en clon limpio) | 25 | 35 | +10 | Incluyó endurecimiento de caché con `mtime_ns`, soporte Linux/macOS en `benchmark.py`, pruebas CI-safe y validación en clon limpio sin el ZIP del DENUE (`38 passed, 1 skipped` local; `37 passed, 2 skipped` en `CI=true`). |
| **Total E3** | **190 min (3 h 10 min)** | **220 min (3 h 40 min)** | **+30 min (+15.8 %)** | Desviación moderada concentrada en la instrumentación reproducible de la Fase 1 y el endurecimiento multiplataforma de la Fase 6. |

**Análisis de desviaciones de tiempo y limitaciones de medición:**  
* La mayor desviación positiva (+15 min) ocurrió en la **Fase 1 (Línea base)** porque aislar una medición limpia sin contaminar el repositorio exigió configurar un `git worktree`, corregir la serialización de geometrías WKB en el verificador de reproducibilidad y repetir el bloque de 5 corridas tras ajustar el nivel `INFO` del logger para capturar tiempos exactos por etapa.
* La **Fase 6** tomó +10 min adicionales al incorporar pruebas de invalidación de caché con `mtime_ns` y validar la ejecución de `pytest` sobre un clon limpio sin el ZIP del DENUE y simulando `CI=true`.
* **Limitación por variabilidad de corridas:** Todas las mediciones se ejecutaron en una sola máquina Windows 11 con `n=5` corridas y presentaron dispersión visible por procesos de fondo del SO (**rango antes:** `36.22 – 61.04 s` y `757.51 – 789.84 MB`; **rango después:** `17.11 – 30.73 s` y `653.72 – 664.00 MB`). Por ello se reportan siempre medianas junto con rangos completos.

---

## Sección B. Registro y Análisis de Defectos (PSP)

*Referencia de bitácora PSP del estudiante: `calidad/defectos-yair-molina.csv` (continuación lógica tras `D21` de E2).*

**Indicador formal de errores y fallas en E3:**  
**Errores en corrida normal: `0` antes y `0` después; escenarios de falla simulados manejados: `3/6` antes y `6/6` después.**

| ID Defecto | Fase Inyectado | Fase Removido | Tipo de Defecto | Tiempo de Corrección (min) | Descripción y Solución |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **D22** | Desarrollo (Fase 1) | Verificación (Fase 1) | Código | 4 | `UnicodeDecodeError` en `benchmark.py` al hashear la columna `geometry` (WKB `bytes`) de `denue_colima_plata.parquet` con `.astype(str)`. Corregido hasheando `bytes` directamente en `_hash_dataframe_analitico()`. |
| **D23** | Desarrollo (Fase 1) | Verificación (Fase 1) | Código | 3 | `FileNotFoundError` al escribir `perfil_linea_base.txt` porque la ruta relativa de `--profile` se resolvía dentro del `git worktree` temporal. Corregido resolviendo `Path.resolve()` antes de lanzar el subproceso. |
| **D24** | Desarrollo (Fase 1) | Verificación (Fase 1) | Código | 5 | `etapas_sec` quedó vacío (`{}`) en la primera corrida del harness porque `root_logger` inicia en nivel `WARNING` y no capturaba los marcadores `INFO` de cada fase. Corregido fijando `root_logger.setLevel(logging.INFO)` y excluyendo `fecha_hora_validacion` en el hash de reproducibilidad de cuarentena. |
| **D25** | Desarrollo E1 | Escenarios de falla (Fase 1–2) | Robustez / Datos | 8 | `integrar_datos_bronce()` tronaba con un `KeyError: 'fecha'` críptico ante carpeta Bronce vacía o un archivo JSON corrupto sin registrar el archivo dañado. Corregido lanzando `FileNotFoundError` claro si no hay JSON, aislando archivos corruptos a cuarentena (`json_corrupto_bronce`) y lanzando `ValueError` descriptivo si no quedan registros válidos. |
| **D26** | Desarrollo E1 | Escenarios de falla (Fase 1–2) | Calidad / Datos | 6 | Falso positivo silencioso (`OK=1, Cuarentena=0`) en `PuertaCalidad.validar_y_segregar()` cuando faltaban columnas obligatorias, porque Pandera reporta `index=None` en fallos de esquema. Corregido con verificación estructural previa que lanza `ValueError` listando las columnas faltantes. |
| **D27** | Pruebas (Fase 2) | Equivalencia (Fase 2) | Entorno / Git | 5 | Al comparar equivalencia contra el `git worktree`, `banxico_series_raw.json` tenía `mtime` del día actual y ganaba la deduplicación frente a la captura del 16 de noviembre. Corregido extrayendo la referencia exacta de `HEAD` (`1ec2ce5`) con `git archive` sin alterar `mtime`, logrando equivalencia 11/11 (`max_abs_diff_float = 0.0`). |
| **D28** | Optimización (Fase 2) | Revisión final (Fase 6) | Diseño / Portabilidad | 7 | La primera versión del caché del manifiesto usaba solo `(ruta_relativa, tamano_bytes)` (no invalidaba cambios de igual tamaño) y `psutil.peak_wset` solo existe en Windows. Corregido ampliando la clave a `(ruta_relativa, tamano_bytes, mtime_ns)` con prueba de invalidación y corrida en frío, y añadiendo soporte Linux/macOS vía `resource.getrusage().ru_maxrss`. |

**Resumen de lecciones sobre defectos:**  
Los defectos más valiosos (`D25` y `D26`) no aparecieron en corridas felices con datos reales (donde los errores ya eran `0`), sino al diseñar y ejecutar la batería de **6 escenarios de falla simulados**. En particular, descubrir el falso positivo silencioso de `PuertaCalidad` ante columnas ausentes demostró que confiar únicamente en pruebas del "camino feliz" oculta vulnerabilidades críticas ante cambios futuros de esquema. El tiempo total invertido en corregir los 7 defectos (`38 min`) representó el `17.3 %` del tiempo total de E3, manteniéndose bajo gracias a las pruebas automatizadas.

---

## Sección C. Reflexión Personal del Estudiante

1. **Sobre el perfilado (`cProfile`) vs. la intuición al optimizar:**  
   Sin perfilar, mi primera intuición habría sido optimizar el parseo de los 16 archivos JSON de INEGI/Banxico o la detección de atípicos con Isolation Forest. Sin embargo, `cProfile` demostró que el verdadero cuello de botella estaba en la etapa de **linaje** (`17.90 s`, 42.2 % del tiempo total) y en **geoespacial** (`7.75 s`, 18.3 %): `verificar_muestra_linaje()` se estaba ejecutando dos veces por corrida y `linaje.py`/`plata_geo.py` acumulaban más de 106,000 llamadas a `iterrows()`, un `to_dict()` sobre 42 columnas y 75,141 llamadas individuales a `pd.to_numeric()`. Medir primero permitió concentrar el esfuerzo donde el retorno era real y lograr una reducción del **57.0 % en tiempo total** (`42.42 s → 18.24 s`) y **15.8 % en memoria pico** (`787.58 MB → 662.91 MB`) con cambios limpios y mantenibles.

2. **Sobre el equilibrio entre rendimiento, equivalencia estricta y variabilidad de mediciones:**  
   Optimizar un pipeline de datos sin una prueba automática de equivalencia es riesgoso porque cualquier vectorización o cambio de ordenamiento puede alterar silenciosamente promedios, Z-scores o conteos. Ejecutar `equivalencia.py` tras cada paso de la tabla de ablación garantizó que las 11 tablas de Plata, Oro y Cuarentena conservaran exactamente las mismas filas y valores (`max_abs_diff_float = 0.0`, conciliación con `0` descuadre). Asimismo, observar la variabilidad entre corridas en Windows (`36.22–61.04 s` antes; `17.11–30.73 s` después) me enseñó que una sola corrida nunca es evidencia suficiente y que las pruebas de rendimiento en CI compartido deben ser opcionales o usar márgenes amplios para evitar falsos fallos por ruido del entorno.

3. **Sobre licencias abiertas, privacidad y decisión de publicación:**  
   Preparar el paquete `publicacion/` y el *Datasheet for Datasets* dejó claro que "datos públicos en internet" no equivale automáticamente a "datos redistribuibles sin restricciones". Tras verificar los *Términos de Libre Uso del INEGI* (DOF 27/11/2014) y la página oficial de salvedad y políticas de uso del Banco de México (`https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html`), se publicó la versión **`1.0.1`** del dataset en **Zenodo** bajo licencia **CC BY 4.0** (**DOI v1.0.1:** [`10.5281/zenodo.24660077`](https://doi.org/10.5281/zenodo.24660077); **DOI de todas las versiones:** [`10.5281/zenodo.24658772`](https://doi.org/10.5281/zenodo.24658772); historial: v1.0.0 `10.5281/zenodo.24658773` tuvo documentación sin corregir y no debe usarse como referencia), conservando `publicacion/solo_inegi/` como alternativa local 100 % INEGI. Excluir los puntos individuales de `datos/plata/denue_colima_plata.*` y publicar únicamente agregados de Capa Oro protege la privacidad de microcomerciantes (personas físicas) sin sacrificar la utilidad analítica para el estudio del comercio escolar en Colima.
   - **Referencia para citar:** Molina Díaz, Y. A. (2026). Trusted Data Lab: Dataset Curado de Precios al Consumidor (INPC), Tipo de Cambio FIX y Densidad Comercial Escolar en Colima (v1.0.1) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.24660077

4. **Checklist de cierre verificado antes de crear el tag `e3`:**  
   - [x] Dataset publicado en Zenodo (v1.0.1, CC BY 4.0): DOI v1.0.1 `10.5281/zenodo.24660077`, DOI de todas las versiones `10.5281/zenodo.24658772`; copia exacta verificada (`15/15` OK) en `publicacion/_subir_zenodo/`.  
   - [x] `src/ui/` mantenido fuera del empaquetado `publicacion/` y recomendado fuera del commit/tag `e3`.  
   - [x] Pruebas verificadas localmente (`39 passed`) y en clon limpio sin ZIP DENUE (`38 passed, 1 skipped`; `37 passed, 2 skipped` en `CI=true`).  
   - [ ] Actualizar `calidad/tiempo-yair-molina.csv` y `calidad/defectos-yair-molina.csv` con esta bitácora antes de crear el tag `e3`.  
   - [ ] Revisar tiempos reales en la pestaña **Actions** de GitHub tras hacer push.
