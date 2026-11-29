# Trusted Data Lab — Dataset Curado de Precios al Consumidor (INPC), Tipo de Cambio FIX y Densidad Comercial Escolar en Colima

**Versión:** `1.0.1` (ver `VERSION`)  
**Fecha de publicación:** `2026-11-29`  
**Autor:** Yair Alejandro Molina Díaz — Tecnológico Nacional de México, Instituto Tecnológico de Colima  
**Licencia de los datos derivados:** CC BY 4.0 (ver `LICENSE` y términos de las fuentes de origen abajo)

---

## 1. Descripción General del Conjunto de Datos

Este paquete reúne **5 tablas agregadas de capa Oro** en formatos **Apache Parquet** y **CSV (UTF-8)**, acompañadas de metadatos de citación (`CITATION.cff`), diccionario de variables (`DICCIONARIO_DATOS.md`), licencia (`LICENSE`), archivo de versión (`VERSION`) y sumas de verificación criptográficas en `SHA256SUMS.txt`. **El código fuente del observatorio no se incluye ni se distribuye en este paquete** (solo se publican los datos derivados y su documentación bajo licencia CC BY 4.0).

El conjunto integra series macroeconómicas mensuales de precios al consumidor en México, el tipo de cambio FIX agregado mensualmente y métricas territoriales de densidad comercial escolar en el estado de Colima (por municipio, localidad y AGEB). Todas las tablas incorporan columnas de trazabilidad de linaje con hashes SHA-256 y **no contienen datos personales ni coordenadas de establecimientos individuales**.

### Fechas de Captura de las Fuentes

* **INEGI — INPC (`910392`, `910394`, `910395`, `910397`) y Banco de México — SIE (`SP74625`, `SF43718`):** capturas realizadas entre el **`2026-11-08`** y el **`2026-11-16`** (última captura consolidada: `2026-11-16`, noviembre de 2026).
* **INEGI — DENUE Colima (edición `05/2026`) y Marco Geoestadístico (diciembre de 2025):** capturados el **`2026-11-20`** (noviembre de 2026).

---

## 2. Tablas Incluidas

| Tabla (CSV y Parquet) | Filas | Columnas | Granularidad | Cobertura / Edición |
| :--- | :---: | :---: | :--- | :--- |
| `matriz_mensual_macro` | 538 | 41 | Mensual (nacional) | `1982-01` a `2026-10` |
| `comparativa_sectores` | 1,614 | 20 | Mensual × 3 sectores (nacional) | `1982-01` a `2026-10` |
| `densidad_comercial_escolar_municipios` | 10 | 29 | Municipal (Colima, entidad `06`) | DENUE `05/2026` + Marco Dic. 2025 |
| `densidad_comercial_escolar_localidad` | 26 | 21 | Localidad censada (Colima) | DENUE `05/2026` |
| `densidad_comercial_escolar_ageb` | 487 | 22 | AGEB (Colima) | DENUE `05/2026` |

---

## 3. Cómo Cargar y Verificar Integridad

### Verificación de Integridad con `SHA256SUMS.txt`

```bash
# Linux / macOS
sha256sum -c SHA256SUMS.txt
```

```powershell
# Windows PowerShell
Get-Content SHA256SUMS.txt | ForEach-Object {
    $hash, $file = $_ -split '\s+', 2
    $actual = (Get-FileHash $file -Algorithm SHA256).Hash.ToLower()
    if ($actual -eq $hash) { "OK   $file" } else { "FAIL $file" }
}
```

### Lectura Rápida en Python

```python
import pandas as pd

df_macro = pd.read_parquet("matriz_mensual_macro.parquet")
df_sectores = pd.read_parquet("comparativa_sectores.parquet")
df_municipios = pd.read_parquet("densidad_comercial_escolar_municipios.parquet")

print(df_macro.shape, df_municipios[["municipio", "n_escuelas_basicas", "comercios_por_escuela"]])
```

---

## 4. Atribución de Fuentes y Avisos Importantes

Si reutilizas este conjunto de datos, cita tanto la publicación (ver `CITATION.cff`) como a las instituciones oficiales de origen:

* **INEGI:** Instituto Nacional de Estadística y Geografía (INEGI), https://www.inegi.org.mx — *Índice Nacional de Precios al Consumidor (INPC: claves `910392`, `910394`, `910395`, `910397`), Directorio Estadístico Nacional de Unidades Económicas (DENUE, edición 05/2026) y Marco Geoestadístico (diciembre de 2025)*, conforme a los **Términos de Libre Uso de la Información del INEGI** (https://www.inegi.org.mx/inegi/terminos.html).
* **Banco de México:** **Fuente: Banco de México, Sistema de Información Económica (SIE), https://www.banxico.org.mx** — *Tipo de cambio FIX (`SF43718`)* y *Subíndice subyacente del INPC (`SP74625`)*, conforme a su salvedad y políticas de uso (https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html).
* **Atribución conjunta de la serie `SP74625`:** La serie `SP74625` (*Subíndice subyacente del INPC*) es **distribuida por el Sistema de Información Económica (SIE) del Banco de México, con el INPC y sus componentes elaborados por el INEGI**, por lo que aplican las atribuciones y términos de ambas instituciones.

### Avisos Metodológicos y de Responsabilidad

* **Datos modificados y posibles discrepancias:** Los datos incluidos en este paquete **están modificados** respecto a las series originales (estandarización de fechas, agregación mensual del tipo de cambio diario FIX, cálculo de variaciones porcentuales, rezagos, Z-scores, agregaciones territoriales y columnas de linaje), **pueden diferir de la información definitiva** publicada por las instituciones de origen, y **el Banco de México no responde por discrepancias ni por el uso que terceros hagan de la información**.
* **Cobertura y tipo de precios:** Todos los índices de precios (`910392`, `910394`, `910395`, `910397` y `SP74625`) son de **cobertura nacional y de precios al consumidor** (base `2018=100`), no precios locales de Colima ni precios al mayoreo.
* **Recálculo de Z-scores y modelado:** Las columnas `z_*` fueron calculadas sobre la serie histórica completa (`1982-01` a `2026-10`). En etapas de modelado o pronóstico, cualquier escalado debe ajustarse exclusivamente sobre el conjunto de entrenamiento para evitar fuga de información.
* **Subregistro del comercio informal en DENUE:** Las tablas territoriales contabilizan únicamente unidades económicas fijas o semifijas censadas por el INEGI y no incluyen comercio ambulante no registrado.

---

## 5. Historial de versiones

* **1.0.0 (2026-11-29):** Publicación inicial.
* **1.0.1 (2026-11-29):** Corrige la documentación (`CITATION.cff`, `README.md` y `DICCIONARIO_DATOS.md`) y deja de incluir los `.sha256` individuales; las tablas de datos son idénticas a las de la 1.0.0.
