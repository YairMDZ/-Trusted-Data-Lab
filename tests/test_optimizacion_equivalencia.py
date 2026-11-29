"""
Pruebas automáticas de equivalencia de resultados, conciliación contable,
invalidación de caché incremental de hashes y margen de rendimiento (Entrega E3).
"""

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.pipeline.linaje import construir_manifiesto_bronce, trazar

# Margen amplio tolerante al ruido del SO; además se omite en CI compartido salvo RUN_PERF_TESTS=1
UMBRAL_MANIFIESTO_SEG = 15.0
UMBRAL_TRAZAR_SEG = 10.0


def test_equivalencia_invariantes_oro_y_conciliacion():
    """Verifica que las 5 tablas Oro y la conciliación Plata + Cuarentena conserven sus invariantes exactos."""
    df_macro = pd.read_parquet(BASE_DIR / "datos/oro/matriz_mensual_macro.parquet")
    df_sec = pd.read_parquet(BASE_DIR / "datos/oro/comparativa_sectores.parquet")
    df_mun = pd.read_parquet(BASE_DIR / "datos/oro/densidad_comercial_escolar_municipios.parquet")
    df_loc = pd.read_parquet(BASE_DIR / "datos/oro/densidad_comercial_escolar_localidad.parquet")
    df_ageb = pd.read_parquet(BASE_DIR / "datos/oro/densidad_comercial_escolar_ageb.parquet")

    assert df_macro.shape[1] == 41, "matriz_mensual_macro debe conservar 32 cols base + 9 linaje = 41"
    assert len(df_macro) >= 538
    assert df_sec.shape[1] == 20
    assert len(df_mun) == 10, "Deben existir exactamente los 10 municipios de Colima"
    assert len(df_loc) == 26
    assert len(df_ageb) == 487

    # Verificar un valor ancla histórico exacto (tolerancia 1e-6)
    fila_sep = df_macro[pd.to_datetime(df_macro["fecha"]) == pd.Timestamp("2026-09-01")].iloc[0]
    assert np.isclose(float(fila_sep["inpc_mercancias"]), 152.518196161, atol=1e-6)

    # Verificar suma de establecimientos geoespaciales municipales = 4,504 en Plata
    df_plata_geo = pd.read_parquet(BASE_DIR / "datos/plata/denue_colima_plata.parquet")
    assert int(df_mun["n_unidades_estudio"].sum()) == len(df_plata_geo) == 4504


def test_cache_manifiesto_invalida_al_cambiar_archivo_y_recalcula_en_frio(tmp_path):
    """
    Comprueba que:
    1. En una corrida en frío (sin manifiesto previo) se calculan todos los hashes SHA-256.
    2. Si un archivo cambia su contenido (incluso manteniendo el mismo tamaño en bytes) y su mtime_ns,
       la clave (ruta_relativa, tamano_bytes, mtime_ns) invalida la entrada y recalcula el hash real.
    """
    bronce = tmp_path / "bronce"
    linaje = tmp_path / "linaje"
    bronce.mkdir()
    archivo = bronce / "inegi_inpc_raw_20260101_000000.json"

    # Corrida 1 (en frío): no existe manifiesto_bronce.parquet
    contenido_1 = '{"metadata": {"fecha_extraccion_utc": "2026-01-01T00:00:00Z"}, "val": "AAAA"}'
    archivo.write_text(contenido_1, encoding="utf-8")
    sha_esperado_1 = hashlib.sha256(archivo.read_bytes()).hexdigest()

    df1 = construir_manifiesto_bronce(bronze_dir=bronce, linaje_dir=linaje)
    assert len(df1) == 1
    assert df1["sha256"].iloc[0] == sha_esperado_1
    assert "mtime_ns" in df1.columns

    # Modificar contenido con EXACTAMENTE el mismo tamaño en bytes y forzar mtime distinto
    contenido_2 = '{"metadata": {"fecha_extraccion_utc": "2026-01-01T00:00:00Z"}, "val": "BBBB"}'
    assert len(contenido_2.encode("utf-8")) == len(contenido_1.encode("utf-8"))
    archivo.write_text(contenido_2, encoding="utf-8")
    st_new = archivo.stat()
    os.utime(archivo, ns=(st_new.st_atime_ns, st_new.st_mtime_ns + 5_000_000_000))
    sha_esperado_2 = hashlib.sha256(archivo.read_bytes()).hexdigest()
    assert sha_esperado_2 != sha_esperado_1

    # Corrida 2: debe invalidar la entrada en caché y recalcular el nuevo hash
    df2 = construir_manifiesto_bronce(bronze_dir=bronce, linaje_dir=linaje)
    assert df2["sha256"].iloc[0] == sha_esperado_2


@pytest.mark.skipif(
    os.getenv("CI") == "true" and os.getenv("RUN_PERF_TESTS") != "1",
    reason="Prueba de margen de rendimiento omitida en CI compartido por ruido de CPU; usar RUN_PERF_TESTS=1 para forzar.",
)
def test_rendimiento_operaciones_optimizadas_dentro_de_margen(tmp_path):
    """
    Comprueba que las operaciones críticas optimizadas (manifiesto incremental y
    rastreo trazar) no degraden más allá de un margen amplio tolerante al ruido.
    Escribe en tmp_path para no mutar el manifiesto versionado en clones sin ZIP.
    """
    t0 = time.perf_counter()
    df_man = construir_manifiesto_bronce(linaje_dir=tmp_path)
    dt_man = time.perf_counter() - t0
    assert len(df_man) >= 15
    assert dt_man < UMBRAL_MANIFIESTO_SEG, f"Manifiesto excedió margen: {dt_man:.2f}s >= {UMBRAL_MANIFIESTO_SEG}s"

    t1 = time.perf_counter()
    res = trazar("oro:densidad_comercial_escolar_municipios:002")
    dt_trazar = time.perf_counter() - t1
    assert res["n_registros_origen"] == 956
    assert dt_trazar < UMBRAL_TRAZAR_SEG, f"trazar() excedió margen: {dt_trazar:.2f}s >= {UMBRAL_TRAZAR_SEG}s"


def test_evidencia_mediciones_e3_registrada_y_mejora_verificada():
    """Comprueba que las mediciones crudas antes/después existen y documentan la mejora real."""
    p_antes = BASE_DIR / "docs/E3/mediciones/linea_base.json"
    p_despues = BASE_DIR / "docs/E3/mediciones/despues.json"
    assert p_antes.exists() and p_despues.exists()

    antes = json.loads(p_antes.read_text(encoding="utf-8"))
    despues = json.loads(p_despues.read_text(encoding="utf-8"))
    assert antes["n_corridas"] >= 5 and despues["n_corridas"] >= 5
    assert despues["resumen"]["tiempo_total_sec"]["mediana"] < antes["resumen"]["tiempo_total_sec"]["mediana"]
    assert despues["reproducibilidad_2_corridas"]["todas_identicas"] is True
