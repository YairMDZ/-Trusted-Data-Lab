# Observatorio de Datos — Comercio Minorista en Puestos Escolares (Colima, México)

**Versión del paquete:** `1.0.0` (ver [`VERSION`](VERSION))  
**Datasheet completo (Gebru et al.):** [`docs/E3/datasheet.md`](../docs/E3/datasheet.md)  
**Licencias:** Datos derivados propuestos bajo **CC BY 4.0** (sujetos a los términos de origen de INEGI y Banxico detallados en [`LICENSE`](LICENSE)); código fuente bajo **MIT**.

---

## 1. Contenido del Paquete y Variantes Disponibles

Este paquete contiene **exclusivamente las 5 tablas agregadas de Capa Oro** en formatos **Apache Parquet** y **CSV (UTF-8)**, cada una acompañada de su suma de verificación criptográfica `.sha256` y consolidada en [`SHA256SUMS.txt`](SHA256SUMS.txt). **No contiene puntos individuales de establecimientos ni campos personales** (`datos/plata/denue_colima_plata.*` está excluido).

Se entregan **dos variantes**, siendo **`publicacion/completo/` la variante recomendada**:

| Variante | Carpeta | Contenido | Estado de Licencia / Redistribución |
| :--- | :--- | :--- | :--- |
| **Completa — INEGI + Banxico *(Recomendada)*** | [`completo/`](completo/) | 5 tablas Oro completas, incluyendo subíndice subyacente (`SP74625`) y tipo de cambio FIX (`SF43718`) de Banxico | **INEGI:** verificado (`DOF 27/11/2014`). **Banxico:** verificado (con enlace) en política general del sitio; aplicabilidad a la API del SIE es una interpretación (ver notas y pendiente sobre fuente de `SP74625` abajo) |
| **Solo INEGI *(Alternativa conservadora)*** | [`solo_inegi/`](solo_inegi/) | 5 tablas Oro derivadas 100 % de INEGI (excluye las 9 columnas de Banxico `SP74625` y `SF43718` en `matriz_mensual_macro`) | **Verificado:** 100 % cubierta por los *Términos de Libre Uso de la Información del INEGI* (DOF 27/11/2014) citando fuente |

### Tablas Incluidas en Cada Variante

1. `matriz_mensual_macro.{parquet,csv}` — Serie mensual consolidada de precios nacionales al consumidor (1982-01 a 2026-10; 538 filas × 41 cols en `completo`, 538 × 32 en `solo_inegi`).
2. `comparativa_sectores.{parquet,csv}` — Formato largo sectorial de INPC Mercancías (`910394`), Servicios (`910395`) y Agropecuarios (`910397`) (1,614 filas × 20 cols).
3. `densidad_comercial_escolar_municipios.{parquet,csv}` — Agregado geoespacial por los 10 municipios de Colima (10 filas × 29 cols).
4. `densidad_comercial_escolar_localidad.{parquet,csv}` — Agregado por localidad urbana/rural censada (26 filas × 21 cols).
5. `densidad_comercial_escolar_ageb.{parquet,csv}` — Agregado por Área Geoestadística Básica (487 filas × 22 cols).

---

## 2. Cómo Cargar y Verificar Integridad

### Verificación SHA-256 (PowerShell / Bash)

```powershell
# PowerShell (desde la carpeta publicacion/)
Get-Content SHA256SUMS.txt | ForEach-Object {
    $hash, $file = $_ -split '\s+', 2
    $actual = (Get-FileHash $file -Algorithm SHA256).Hash.ToLower()
    if ($actual -eq $hash) { "OK   $file" } else { "FAIL $file" }
}
```

```bash
# Linux / macOS
sha256sum -c SHA256SUMS.txt
```

### Lectura rápida en Python

```python
import pandas as pd

# Variante recomendada: completo/ (INEGI + Banxico)
df_macro = pd.read_parquet("publicacion/completo/matriz_mensual_macro.parquet")
df_mun = pd.read_parquet("publicacion/completo/densidad_comercial_escolar_municipios.parquet")

print(df_macro.shape, df_mun[["municipio", "n_escuelas_basicas", "comercios_por_escuela"]])
```

---

## 3. Atribución Obligatoria, Estado Legal y Avisos

Si reutilizas estos datos derivados, cita tanto al observatorio (ver [`CITATION.cff`](CITATION.cff)) como a las fuentes oficiales originales:

* **INEGI (`verificado (con enlace)`):** Instituto Nacional de Estadística y Geografía (INEGI). *Índice Nacional de Precios al Consumidor (INPC), Directorio Estadístico Nacional de Unidades Económicas (DENUE) 05/2026 y Marco Geoestadístico, diciembre 2025*. Consultado en noviembre de 2026 en https://www.inegi.org.mx/. Los *Términos de Libre Uso de la Información del INEGI* (`https://www.inegi.org.mx/inegi/terminos.html`, DOF 27/11/2014) siguen aplicando a los datos de origen.
* **Banco de México (`verificado (con enlace)` — paquete `completo/`):**  
  **"Fuente: Banco de México, Sistema de Información Económica (SIE), https://www.banxico.org.mx"**  
  * **Política verificada:** La página oficial [`https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html`](https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html) autoriza de manera general la reproducción o el uso de la información de su sitio, condicionada a mencionar la fuente y la dirección de Internet del Banco de México, y establece que el Banco no asume responsabilidad por discrepancias ni por el uso de terceros.
  * **Aclaración importante:** Dicha página **no menciona la API del SIE de forma explícita**; su aplicabilidad al SIE es una **interpretación**, no una confirmación expresa del Banco de México.
  * **Pendiente de verificación por el estudiante:** Verificar en los metadatos del SIE la fuente original de `SP74625` (si proviene del INEGI, aplican también los Términos de Libre Uso del INEGI).
  * **Aviso obligatorio sobre los datos de `publicacion/completo/`:** Los datos aquí publicados **están modificados** respecto a las series crudas originales (estandarización de calendario, agregación mensual del tipo de cambio FIX, variaciones porcentuales, rezagos y Z-scores), **pueden diferir de la información definitiva** publicada por el Banco de México, y **el Banco de México no responde por discrepancias ni por el uso que terceros hagan de esta información**.
