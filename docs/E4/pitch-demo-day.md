# Guion de Pitch (7 min), Demo en Vivo y Preguntas Cruzadas — Demo Day (E4)

**Proyecto:** Trusted Data Lab — Observatorio de Datos para el Comercio Minorista en Puestos Escolares (Colima, México)  
**Expositor:** Yair Alejandro Molina Díaz | **Fecha de defensa:** Miércoles 2 de diciembre de 2026  
**Formato:** 7 minutos de presentación + demostración en vivo | 5 minutos de preguntas cruzadas del jurado

---

## 1. Estructura Cronometrada del Pitch (7:00 min)

| Bloque | Tiempo | Diapositiva | Qué decir (ideas clave) y acción en pantalla |
| :--- | :---: | :---: | :--- |
| **1. Gancho y Problema Real** | `0:00 – 1:00` | Slide 1–2 | *"En Colima, cientos de familias viven de puestos escolares afuera de primarias y secundarias. Entrevistamos a una comerciante real: compra cajas en Sam's Club solo cuando se le acaba el producto, sin saber si el azúcar, dulces o refrescos están en pico de precios, y sufre dos choques: calor de verano vs. vacaciones SEP."* Mostrar ficha de la entrevista E0 y preguntas analíticas E1–E3. |
| **2. Arquitectura Medallion y Fuentes** | `1:00 – 2:15` | Slide 3 | Explicar flujo **Bronce → Cuarentena / Plata → Oro + Linaje → Zenodo**. Destacar: 100 % fuentes oficiales abiertas (**INEGI INPC**, **Banxico SIE**, **DENUE 05/2026**, **Marco Geoestadístico GAIA**), sin scraping agresivo (`User-Agent` identificable + pausas de 2.0 s). Resaltar la regla de oro: **nada se borra en silencio** (`104,653 = 11,650 + 93,003` en macro; `42,073 = 4,504 + 37,569` en DENUE; discrepancia `0`). |
| **3. Hallazgos, Calidad y Privacidad** | `2:15 – 3:15` | Slide 4 | Mostrar gráficas y mapas: atípicos macro reales conservados (`1987–88`, `1995`, `2020`), `29` campos personales eliminados en Plata DENUE y `0` coordenadas individuales en Oro (solo agregados de 10 municipios, 26 localidades, 487 AGEBs). Destacar contraste territorial: **Colima (3.92)** vs. **Ixtlahuacán (8.60)** comercios/escuela. |
| **4. Optimización E3 y Publicación Zenodo** | `3:15 – 4:15` | Slide 5 | Mostrar la comparativa **Antes vs. Después** guiada por `cProfile`: tiempo mediano **`42.42 s → 18.24 s (−57.0 %)`**, RAM nativa **`787.58 → 662.91 MB (−15.8 %)`**, equivalencia **`11/11` tablas idénticas** (`max_diff=0.0`), manejo de fallas simuladas **`3/6 → 6/6`**. Mostrar el DOI publicado en Zenodo (`10.5281/zenodo.24660077`, v1.0.1, CC BY 4.0) y el *Datasheet for Datasets*. |
| **5. Demostración en Vivo** | `4:15 – 6:15` | Slide 6 (Vivo) | Ejecutar la ruta en vivo (ver Sección 2 abajo): Centro de Mando / pipeline, `trazar()` de linaje hasta Bronce SHA-256, `pytest -v tests/` (`39 passed`), y verificación GitHub Actions en verde. |
| **6. Sostenibilidad y Cierre** | `6:15 – 7:00` | Slide 7–8 | Modelo de negocio y operación continua: costo ~$0/mes usando APIs públicas + GitHub Actions semanal/mensual + Zenodo; valor para cooperativas/microcomerciantes (alertas simples de reabastecimiento antes de picos de calor/regreso a clases) y academia (dataset citable). Cerrar invitando a preguntas del jurado. |

---

## 2. Guion de Demostración en Vivo (2:00 min sin improvisación)

Prepara **antes de pasar al frente**:
1. Una terminal PowerShell ya abierta dentro de `Trusted Data Lab` con el entorno virtual activado (o Python listo).
2. Dos pestañas listas en el navegador:
   - Pestaña A: Repositorio en GitHub (`https://github.com/YairMDZ/-Trusted-Data-Lab`) en la pestaña **Actions** (mostrando los workflows en verde).
   - Pestaña B: Publicación en Zenodo (`https://doi.org/10.5281/zenodo.24660077`) y si corres el Centro de Mando local, `http://127.0.0.1:8050`.

### Opción A — Demo Rápida desde Terminal + Navegador (recomendada si tienes 2 min exactos)
Ejecuta estos 3 comandos cortos ya probados (tardan ~15 segundos en total):

```powershell
# 1. Trazabilidad matemática end-to-end: de Capa Oro hasta archivo crudo SHA-256 en Bronce (< 1 s)
python -c "from src.pipeline.linaje import trazar; import json; r = trazar('oro:densidad_comercial_escolar_municipios:002'); print(json.dumps({k: r[k] for k in ['id_registro','fuente','n_registros_origen','hash_captura','archivos_bronce']}, indent=2, ensure_ascii=False))"

# 2. Auditoría de muestra aleatoria contra Bronce real (20/20 = 100%)
python src/pipeline/linaje.py

# 3. Batería completa de 39 pruebas (Pandera, geo, minimización de privacidad, escenarios de falla, equivalencia)
pytest -q tests/
```

### Opción B — Demo con Centro de Mando Interactivo (`src/ui/server.py`)
```powershell
python src/ui/server.py --port 8050
```
1. En `http://127.0.0.1:8050`, mostrar el estado de capas (Bronce / Plata / Oro / Cuarentena / Linaje) y la cartografía de Colima.
2. Disparar **"Suite Completa de Pruebas (QA)"** o consultar un ID de linaje en vivo.
3. Mostrar la pestaña de **GitHub Actions** (`procesar.yml`, `captura.yml`, `denue.yml`) y la página del DOI en **Zenodo**.

---

## 3. Banco de Respuestas para Preguntas Cruzadas (5:00 min)

1. **¿Por qué usaron INPC nacional en vez de precios reales de Sam's Club o tiendas locales?**  
   *Respuesta:* Para cumplir ética y legalidad desde E0 (cero scraping invasivo a sitios privados con antibot/términos restrictivos). Usamos las series oficiales del INEGI (`910392`, `910394`, `910395`, `910397`) y Banxico (`SP74625`, `SF43718`), declarando explícitamente como **limitación** en el Datasheet que son índices **nacionales al consumidor** y planteando como **hipótesis económica** (no hecho demostrado) su correlación con insumos locales de Sam's Club.

2. **¿Cómo garantizan que no se filtre información personal de microcomerciantes del DENUE?**  
   *Respuesta:* Aplicamos privacidad por diseño en tres niveles: (1) el archivo `.zip` crudo de Bronce está en `.gitignore` y nunca sube al repo público (solo sus metadatos SHA-256); (2) en Capa Plata (`src/denue/plata_geo.py`) descartamos **29 campos** identificadores (`nom_estab`, `raz_social`, `telefono`, `correoelec`, calle, número, colonia, CP); (3) en Capa Oro y en el dataset publicado en Zenodo **no existe ninguna coordenada individual**, solo agregados por municipio, localidad y AGEB, blindados por dos pruebas automáticas en `pytest`.

3. **¿Por qué en E3 reportaron "0 errores antes y 0 después"? ¿Entonces qué mejoró en confiabilidad?**  
   *Respuesta:* Porque en los datos reales del observatorio el pipeline ya ejecutaba con `0` errores y no fabricamos reducciones artificiales. Para medir resiliencia real diseñamos **6 escenarios de falla simulados** (`tests/test_escenarios_falla.py`): antes solo manejaba `3/6` (por ejemplo, `PuertaCalidad` daba un **falso positivo silencioso** cuando faltaba una columna y `integracion.py` tronaba con `KeyError` ante JSON corrupto o carpeta vacía); después maneja **`6/6`** enviando corruptos a cuarentena y lanzando errores explícitos.

4. **¿Qué detectó `cProfile` que no era obvio antes de optimizar?**  
   *Respuesta:* Por intuición habríamos optimizado Isolation Forest o el parseo de JSON; `cProfile` reveló que el **42.2 %** del tiempo estaba en `linaje` (`17.90 s`) por una doble llamada a `verificar_muestra_linaje()` más 106,676 llamadas a `iterrows()` y escaneo cuadrático de 487 AGEBs, y el **18.3 %** en `geoespacial` (`7.75 s`) por leer las 42 columnas del DENUE y llamar `pd.to_numeric()` 75,141 veces. Vectorizando y leyendo solo 12 columnas bajamos de **42.42 s a 18.24 s (−57.0 %)** con **11/11 tablas idénticas** (`max_diff = 0.0`).

5. **¿Por qué existen dos variantes locales en `publicacion/` (`completo/` y `solo_inegi/`) y cuál publicaron en Zenodo?**  
   *Respuesta:* Durante E2 los enlaces legales de Banxico devolvían rechazo TLS (`ConnectionResetError 10054`), por eso creamos `solo_inegi/` como alternativa segura. Después verificamos la página oficial de salvedad de Banxico (`banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html`), agregamos la atribución explícita a INEGI y Banxico (incluyendo el aviso de datos modificados y de `SP74625`), y publicamos la versión completa **`v1.0.1`** en Zenodo bajo CC BY 4.0 (`10.5281/zenodo.24660077`).

6. **¿Cómo garantizan la integridad del manifiesto en GitHub Actions si el `.zip` del DENUE no está en Git?**  
   *Respuesta:* Al correr en CI (`procesar.yml`), el runner no tiene `denue_colima_raw_*.zip`. Ajustamos `src/pipeline/linaje.py` para preservar la entrada del ZIP en `manifiesto_bronce` desde los archivos de metadatos `denue_colima_metadata_*.json` (SHA-256 + tamaño) y omitir únicamente la lectura del binario ausente en la verificación muestral, manteniendo `8/8` validado en CI y `20/20` localmente.

7. **¿Cuál es el modelo de negocio y sostenibilidad real para una comerciante que no sabe programar?**  
   *Respuesta:* La comerciante final **no usa Python ni Parquet**. El pipeline corre gratis cada semana en GitHub Actions; la capa de salida alimenta un canal ligero (tablero simplificado / boletín mensual por WhatsApp o PDF escolar) con tres señales claras: cuándo conviene surtir insumos secos antes de picos inflacionarios, estacionalidad calor vs. calendario SEP, y densidad de competencia escolar por colonia/AGEB. La sostenibilidad se apoya en costo operativo casi cero (~$0 USD/mes en infraestructura pública), patrocinio/alianza con cooperativas escolares o cámaras de comercio locales, y reutilización académica mediante el DOI en Zenodo.
