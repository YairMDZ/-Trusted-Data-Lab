# Datasheet for Datasets — Observatorio de Datos Trusted Data Lab (Colima, México)

**Formato de referencia:** Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Iii, H. D., & Crawford, K. (2021). *Datasheets for Datasets*. Communications of the ACM, 64(12), 86–92.  
**Versión del dataset:** `1.0.1` (29 de noviembre de 2026 — publicado en Zenodo bajo licencia CC BY 4.0)  
**DOI versión 1.0.1:** [`10.5281/zenodo.24660077`](https://doi.org/10.5281/zenodo.24660077)  
**DOI de todas las versiones (apunta siempre a la más reciente):** [`10.5281/zenodo.24658772`](https://doi.org/10.5281/zenodo.24658772)  
**Paquete publicado:** [`publicacion/_subir_zenodo/`](../../publicacion/_subir_zenodo/) (copia exacta de la versión `1.0.1` publicada en Zenodo; variantes locales en [`publicacion/`](../../publicacion/))

---

## 1. Motivación

* **¿Con qué propósito se creó el dataset?**  
  Apoyar el análisis de entorno macroeconómico y densidad comercial territorial para el comercio minorista asociado a puestos escolares en el estado de Colima, México (proyecto académico *Trusted Data Lab*, Ingeniería de Datos). El dataset consolida indicadores oficiales de inflación al consumidor (nacionales) y estructura comercial censada alrededor de escuelas de educación básica en los 10 municipios de Colima.
* **¿Quién creó el dataset y en nombre de quién?**  
  Creado por el estudiante Yair Molina como parte del curso de Ingeniería de Datos (7.º semestre), utilizando únicamente datos públicos institucionales de fuentes oficiales mexicanas (INEGI y, en la variante `completo/`, Banco de México).
* **¿Quién financió su creación?**  
  Proyecto académico sin financiamiento externo ni comercial.

---

## 2. Composición

El paquete publicable contiene **5 tablas agregadas de Capa Oro** en formatos **Apache Parquet** y **CSV (UTF-8)**, disponibles en dos variantes (`publicacion/solo_inegi/` y `publicacion/completo/`). **No se publican puntos individuales de establecimientos ni datos personales** (`datos/plata/denue_colima_plata.*` queda excluido).

### A. Inventario de Tablas y Cobertura

| Tabla (`publicacion/`) | Registros | Columnas (`completo` / `solo_inegi`) | Granularidad | Periodo / Edición |
| :--- | :---: | :---: | :--- | :--- |
| `matriz_mensual_macro` | 538 | 41 / 32 | Mensual (nacional) | `1982-01` a `2026-10` |
| `comparativa_sectores` | 1,614 | 20 / 20 | Mensual × 3 sectores (nacional) | `1982-01` a `2026-10` |
| `densidad_comercial_escolar_municipios` | 10 | 29 / 29 | Municipal (Colima, entidad `06`) | DENUE `05/2026` + Marco Dic. 2025 |
| `densidad_comercial_escolar_localidad` | 26 | 21 / 21 | Localidad censada (Colima) | DENUE `05/2026` |
| `densidad_comercial_escolar_ageb` | 487 | 22 / 22 | AGEB (Colima) | DENUE `05/2026` |

### B. Series y Fuentes Literales de Origen

* **INEGI — API BIE-BISE (INPC, cobertura nacional `00`, precios al consumidor, unidad literal `Índice base 2018=100`):**
  - `910392`: *Índice general* (694 obs. en Plata: `1969-01` a `2026-10`; 538 meses en ventana común de Oro).
  - `910394`: *Mercancías* (538 obs.: `1982-01` a `2026-10`).
  - `910395`: *Servicios* (538 obs.: `1982-01` a `2026-10`).
  - `910397`: *Agropecuarios* (538 obs.: `1982-01` a `2026-10`).
* **Banco de México — API SIE *(incluido únicamente en `publicacion/completo/`; excluido en `publicacion/solo_inegi/`)*:**
  - `SP74625`: *Subíndice subyacente del INPC* (`Índice base 2018=100`, 538 obs. válidas `1982-01` a `2026-10`).
  - `SF43718`: *Tipo de cambio FIX* (`Pesos por Dólar`, frecuencia diaria hábil; 8,799 obs. en Plata de `1991-11-12` a `2026-11-13`, agregadas a 421 meses en Plata y cruzadas en Oro).
* **INEGI — DENUE Colima (`06`, edición `05/2026`, 42,073 unidades crudas → 4,504 en las 15 clases SCIAN de estudio):**
  - Escuelas básicas (`611111`, `611112`, `611121`, `611122`, `611131`, `611132`, `611141`, `611142`, `611151`, `611152`, `611161`, `611162`), abarrotes (`461110`), dulcerías y repostería (`461160`), helados y paletas (`461170`).
* **INEGI — Marco Geoestadístico Municipal (servicio GAIA `wscatgeo v2`, diciembre de 2025):** 10 polígonos municipales de Colima con población del Censo 2020 y áreas en `EPSG:6372` (separando `area_km2_oficial` y `area_km2_continental` sin el Archipiélago de Revillagigedo).

### C. Faltantes Estructurales, Meses Incompletos y Minimización

* **Faltante estructural en `SP74625` antes de 1982:** En los archivos crudos de Banxico existen 156 meses distintos (`1969-01` a `1981-12`) con literal `"N/E"` (hipótesis: el índice subyacente no se publicaba antes de 1982). **No se imputaron**; se segregan a cuarentena con motivo explícito y la matriz Oro inicia en `1982-01`.
* **Ausencia histórica de tipo de cambio FIX (`SF43718`) de `1982-01` a `1991-10`:** La serie inicia el `1991-11-12`. En `matriz_mensual_macro` (variante `completo/`), esos 118 meses permanecen vacíos (`NaN`, **no imputados**) acompañados de la bandera booleana `tc_disponible = False`.
* **Mes incompleto en tipo de cambio mensual:** Noviembre de 2026 cuenta únicamente con cotizaciones hábiles parciales (hasta el `2026-11-13` en la captura del `2026-11-16`), por lo que no corresponde a un mes cerrado (y en `matriz_mensual_macro` el corte mensual común llega hasta `2026-10`, mes cerrado).
* **Datos personales y privacidad:** El DENUE crudo contiene 29 campos de identificación/domicilio (razón social, nombre comercial que en microempresas suele ser el nombre de la persona física, teléfono, correo, sitio web, calle, número exterior, colonia, código postal y manzana). Todos fueron **eliminados en Capa Plata** y el paquete publicable contiene **exclusivamente agregados territoriales** en Municipio, Localidad y AGEB sin coordenadas individuales.

---

## 3. Proceso de Recolección

* **Mecanismos:**
  - Series INPC y Banxico: extracción vía APIs REST oficiales (`src/extractor.py`) con `User-Agent` identificable, pausas éticas de `2.0 s` y sin reintentos agresivos; capturas automatizadas semanalmente en GitHub Actions (`captura.yml`).
  - DENUE Colima y Marco Geoestadístico: descarga masiva oficial estatal abierta (`denue_06_csv.zip`) y servicio GAIA `wscatgeo v2` (`src/denue/extractor_denue.py`) con sonda previa cortés opcional, pausa ética de `2.0 s` y verificación criptográfica SHA-256 contra manifiesto.
* **Sesgos conocidos de la recolección:**
  - **Subregistro del comercio informal y ambulante en el DENUE:** El DENUE censado por INEGI registra únicamente establecimientos con ubicación fija o semifija visible. **No captura puestos escolares ambulantes o informales sin establecimiento fijo** (como el caso documentado en la entrevista de campo de E0). Por lo tanto, las densidades comerciales miden exclusivamente establecimientos censados formal/semiformalmente por INEGI.
  - **Escala nacional de los índices de precios:** Las series activas del INPC (`910392`–`910397` y `SP74625`) son **nacionales (`00`) y al consumidor**, no precios locales de Colima ni precios al mayoreo.
  - **Inexistencia de clase SCIAN única para fiestas y piñatas:** No existe una clase SCIAN exclusiva para "artículos para fiestas y piñatas"; se reporta honestamente sin equivalencias inventadas y se usa la clase literal `461160`.

---

## 4. Preprocesamiento, Limpieza y Etiquetado

* **Arquitectura Medallion sin borrado silencioso:** Todo registro descartado (series legadas `628xxx`/`SP1`, literales `"N/E"`, duplicados entre capturas históricas donde prevalece la más reciente, y las 37,569 unidades DENUE fuera de las 15 clases SCIAN) se registra en `datos/cuarentena/` con regla y motivo auditable, verificando conciliación contable estricta (`entrada == Plata + Cuarentena`, discrepancia `0`).
* **Puerta de Calidad automática:** Esquemas declarativos Pandera (`lazy=True`) en series macro y datos geoespaciales, más contención espacial en polígonos de Colima (`EPSG:4326` almacenamiento, `EPSG:6372` áreas métricas). Con los datos reales hubo **0 violaciones** de tipo, rango o geometría.
* **Atípicos:** Los choques inflacionarios históricos reales (1987–1988, 1995, 2020) **no se eliminaron ni truncaron**; se señalizan mediante banderas (`es_atipico_iqr`, `es_atipico_mad`, `es_atipico_iforest`).
* **Recálculo de columnas Z-score:** En `matriz_mensual_macro`, al incorporar un nuevo mes de captura, los valores pasados de niveles, variaciones, rezagos y tipo de cambio se conservan intactos, **salvo las columnas Z-score (`z_*`) que se recalculan sobre la serie completa**. En etapas de modelado o pronóstico, cualquier escalado debe ajustarse (*fit*) exclusivamente sobre el conjunto de entrenamiento para evitar fuga de datos (*look-ahead bias*).
* **Etiquetas de dominio:** `es_temporada_calor` (meses 4–8) y `supuesto_ciclo_escolar` son **supuestos aproximados del dominio**, no variables oficiales del INEGI.

---

## 5. Usos

### Usos Recomendados
* Análisis exploratorio e histórico de inflación nacional agregada por subíndice al consumidor (`910392`, `910394`, `910395`, `910397`).
* Ejercicios académicos de pronóstico de series temporales, descomposición estacional y evaluación de rezagos (ajustando escaladores únicamente en entrenamiento).
* Comparación de grupos sectoriales (Mercancías vs. Servicios vs. Agropecuarios) y análisis de volatilidad macroeconómica.
* Estudios territoriales agregados de densidad comercial escolar por municipio, localidad o AGEB en el estado de Colima (siempre declarando el subregistro del comercio informal).

### Usos NO Recomendados
* **Decidir precios específicos de productos minoristas** (dulces, papelería o botanas) directamente a partir de subíndices agregados.
* **Inferir inflación local exclusiva del municipio de Colima** o precios al mayoreo a partir de índices nacionales al consumidor.
* **Intentar identificar, ubicar o perfilar establecimientos o personas físicas individuales** a partir de las tablas agregadas (o cruzar agregados AGEB con fuentes externas para reidentificación).
* **Tomar decisiones crediticias, fiscales, regulatorias o comerciales automatizadas sobre personas o negocios concretos.**

---

## 6. Distribución y Estado Legal de Licencias

* **Disponibilidad y publicación:** **Publicado en Zenodo** (versión `1.0.1`, licencia **CC BY 4.0**, 29 de noviembre de 2026). La copia exacta de los archivos publicados reside en [`publicacion/_subir_zenodo/`](../../publicacion/_subir_zenodo/) con sumas criptográficas verificables en [`publicacion/_subir_zenodo/SHA256SUMS.txt`](../../publicacion/_subir_zenodo/SHA256SUMS.txt).
  - **DOI versión `1.0.1`:** [`10.5281/zenodo.24660077`](https://doi.org/10.5281/zenodo.24660077)
  - **DOI de todas las versiones (siempre apunta a la más reciente):** [`10.5281/zenodo.24658772`](https://doi.org/10.5281/zenodo.24658772)
  - **Referencia para citar:**  
    > Molina Díaz, Y. A. (2026). Trusted Data Lab: Dataset Curado de Precios al Consumidor (INPC), Tipo de Cambio FIX y Densidad Comercial Escolar en Colima (v1.0.1) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.24660077
  - **Historial de versiones en Zenodo:**
    - `1.0.1` (2026-11-29, DOI `10.5281/zenodo.24660077`): versión vigente; corrige la documentación (`CITATION.cff`, `README.md` y `DICCIONARIO_DATOS.md`) y elimina los `.sha256` individuales; las 10 tablas de datos son idénticas a la `1.0.0`.
    - `1.0.0` (2026-11-29, DOI `10.5281/zenodo.24658773`): publicación inicial (documentación sin corregir; registrada únicamente para trazabilidad histórica — no usar como referencia).
* **Licencia de los datos derivados publicados:** **CC BY 4.0** (`https://creativecommons.org/licenses/by/4.0/legalcode`). El paquete publicado en Zenodo contiene únicamente datos y documentación (no incluye código fuente).
* **Estado de verificación legal de fuentes primarias:**
  - **INEGI — `[VERIFICADO]`:** Los *Términos de Libre Uso de la Información del INEGI* (Acuerdo publicado en el DOF el 27 de noviembre de 2014, enlace oficial: `https://www.inegi.org.mx/inegi/terminos.html`) autorizan copiar, publicar, distribuir y adaptar la información (incluyendo uso comercial) citando la fuente y fecha sin sugerir respaldo oficial. **Importante:** aunque los archivos derivados del paquete se proponen bajo CC BY 4.0, **los Términos de Libre Uso del INEGI siguen aplicando íntegramente a los datos de origen** (`https://www.inegi.org.mx/inegi/terminos.html`), por lo que cualquier reutilizador debe mantener la atribución al INEGI y respetar sus restricciones sobre respaldo institucional. La variante **`publicacion/solo_inegi/`** cumple íntegramente con esta verificación.
  - **Banco de México — `verificado (con enlace)`:** La página oficial de salvedad y políticas de uso del Banco de México (`https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html`) autoriza de manera general la reproducción o el uso de la información publicada en su sitio, condicionada a mencionar la fuente y la dirección de Internet del Banco de México, y establece que el Banco no asume responsabilidad por discrepancias ni por el uso que terceros hagan de dicha información.
    - *Aclaración metodológica y legal:* dicha página **no menciona de forma explícita la API del SIE**, por lo que extender esa autorización general al consumo vía API del SIE constituye una **interpretación** y no una confirmación expresa del Banco de México.
    - *Pendiente de verificación por el estudiante:* confirmar directamente en los metadatos del SIE la fuente primaria de la serie `SP74625` (si su fuente original es el INEGI, aplican simultáneamente los Términos de Libre Uso del INEGI).
    - *Atribución y aviso obligatorios para la variante recomendada (`publicacion/completo/`):* **"Fuente: Banco de México, Sistema de Información Económica (SIE), https://www.banxico.org.mx"**. Aviso: los datos incluidos han sido **modificados** (filtrados, estandarizados, agregados mensualmente y enriquecidos con variaciones, rezagos y Z-scores), **pueden diferir de la información definitiva** publicada por el Banco de México y **el Banco de México no responde por discrepancias ni por el uso de terceros**.
  - **Variantes disponibles:** Se recomienda **`publicacion/completo/`** (INEGI + Banxico) con la atribución y avisos anteriores; se conserva **`publicacion/solo_inegi/`** como alternativa conservadora 100 % INEGI.
  - **LFPDPPP (redistribución de Bronce) — `[PENDIENTE DE VERIFICACIÓN POR EL ESTUDIANTE]`:** No afecta al paquete publicable porque este excluye la Capa Bronce y los puntos individuales de Capa Plata.

---

## 7. Mantenimiento

* **Responsable y contacto:** Yair Molina — Repositorio oficial: `https://github.com/sephoyamd-tech/-Trusted-Data-Lab` *(correo/contacto institucional: `[COMPLETAR POR EL ESTUDIANTE]`)*.
* **Frecuencia de actualización:**
  - Series macroeconómicas: captura semanal automatizada (`captura.yml`, lunes 12:00 UTC) y procesamiento (`procesar.yml`, lunes 13:00 UTC).
  - DENUE y Marco Geoestadístico: verificación mensual automatizada (`denue.yml`, día 1 de cada mes 14:00 UTC; INEGI suele publicar cortes semestrales).
* **Versionado:** Versionado semántico en `publicacion/VERSION` (`MAYOR.MENOR.PARCHE`): `MAYOR` para cambios de esquema incompatibles, `MENOR` para nuevas observaciones mensuales o cortes del DENUE, `PARCHE` para correcciones de documentación o metadatos.
* **Regeneración del paquete:** Ejecutar `python src/pipeline/run.py` seguido de `python src/pipeline/empaquetar_publicacion.py` y verificar con `pytest -v tests/`.
