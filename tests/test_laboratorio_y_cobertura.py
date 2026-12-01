"""
Pruebas automáticas del Laboratorio Estadístico (U3–U5) y cobertura del pipeline
de transformación, limpieza, reducción y equivalencia (Sello TDL >= 60%).
"""

import json
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.pipeline.equivalencia import comparar_tablas
from src.pipeline.limpieza import diagnosticar_faltantes, detectar_atipicos
from src.pipeline.transformacion import transformar_y_normalizar
from src.pipeline.reduccion import construir_capa_oro
from laboratorio.ejecutar_laboratorio import (
    ejecutar_experimento_factorial,
    ejecutar_multivariado,
    ejecutar_series_tiempo,
)


def test_resultados_laboratorio_estadistico_completos():
    """Verifica que existen los resultados, figuras y notebooks del laboratorio U3–U5."""
    res_path = BASE_DIR / "laboratorio" / "resultados_estadisticos.json"
    assert res_path.exists(), "Debe existir laboratorio/resultados_estadisticos.json"
    data = json.loads(res_path.read_text(encoding="utf-8"))

    # E1 Series de tiempo: 4 modelos evaluados, Ljung-Box y pronóstico 6m
    st = data["series_tiempo"]
    assert len(st["comparativa_modelos"]) == 4
    assert len(st["pronostico_6m"]) == 6
    assert st["ljung_box"]["lag_6_pvalue"] > 0.05

    # E2 DoE: 16 corridas 2^3, normalidad de residuos y 50% ahorro en 2^(4-1)
    doe = data["experimento_factorial"]
    assert doe["diseno_23"]["n_corridas"] == 16
    assert doe["diseno_23"]["reduccion_optimo_vs_peor_pct"] > 50.0
    assert doe["diseno_24_vs_fraccionado"]["ahorro_corridas_pct"] == 50.0

    # E3 Multivariado: >= 5 variables, PCA y MANOVA (Wilks y Pillai)
    mv = data["multivariado"]
    assert len(mv["variables"]) >= 5
    assert mv["pca"]["varianza_acumulada_pct"][1] > 60.0
    assert mv["manova"]["pillai_pvalue"] < 0.05

    # Notebooks y figuras
    for nb in [
        "01_series_pronosticos.ipynb",
        "02_experimento_factorial.ipynb",
        "03_multivariado_pca_manova.ipynb",
    ]:
        assert (BASE_DIR / "laboratorio" / nb).exists()


def test_laboratorio_reproducible_en_vivo():
    """Verifica que los 3 módulos estadísticos (U3, U4, U5) corren de forma reproducible."""
    st = ejecutar_series_tiempo()
    assert len(st["comparativa_modelos"]) == 4
    assert st["ljung_box"]["lag_6_pvalue"] > 0.05

    doe = ejecutar_experimento_factorial()
    assert doe["diseno_23"]["n_corridas"] == 16
    assert doe["diseno_23"]["reduccion_optimo_vs_peor_pct"] > 50.0

    mv = ejecutar_multivariado()
    assert mv["n_observaciones"] >= 400
    assert 0.0 < mv["manova"]["wilks_lambda"] < 1.0
    assert 0.0 < mv["manova"]["pillai_trace"] < 2.0


def test_equivalencia_consigo_mismo():
    """Verifica que comparar_tablas contra el mismo directorio reporta 11/11 equivalentes (diff=0.0)."""
    rep = comparar_tablas(BASE_DIR, BASE_DIR)
    assert rep["todas_equivalentes"] is True
    assert len(rep["detalle"]) == 11
    assert all(d["max_abs_diff_float"] == 0.0 for d in rep["detalle"])


def test_limpieza_transformacion_y_oro_en_tmp(tmp_path):
    """Ejercita limpieza, transformación y reducción sobre Plata real escribiendo en tmp_path."""
    df_plata = pd.read_parquet(BASE_DIR / "datos/plata/tabla_plata_long.parquet")
    df_tc = pd.read_parquet(BASE_DIR / "datos/plata/tipo_cambio_mensual.parquet")

    diag = diagnosticar_faltantes(df_plata)
    assert len(diag) == 6

    df_limpio, resumen_atip = detectar_atipicos(df_plata)
    assert "es_atipico_iqr" in df_limpio.columns
    assert len(resumen_atip) == 6

    df_norm, params, df_vif = transformar_y_normalizar(
        df_limpio, parametros_path=tmp_path / "parametros_escalamiento.json"
    )
    assert (tmp_path / "parametros_escalamiento.json").exists()
    assert len(params) == 6
    assert len(df_vif) == 3

    matriz, comp, verif = construir_capa_oro(
        df_plata_long=df_norm,
        df_tc_mensual=df_tc,
        oro_dir=tmp_path,
        diccionario_path=tmp_path / "diccionario.md",
    )
    assert len(matriz) >= 538
    assert len(comp) >= 1614
    assert (tmp_path / "diccionario.md").exists()
    assert verif["cumple_minimo_36"].eq("SÍ").all()
