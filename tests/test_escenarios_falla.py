"""
Batería de pruebas unitarias para los 6 escenarios de falla simulados (Entrega E3).
Verifica que el pipeline maneje de forma predecible y auditable:
1. JSON corrupto en Bronce (aísla en cuarentena y lanza ValueError claro si no hay registros válidos; continúa si existen JSON válidos).
2. Carpeta de Bronce sin archivos JSON (lanza FileNotFoundError claro).
3. Columna obligatoria ausente en Puerta de Calidad (lanza ValueError en lugar de falso positivo).
4. Token ausente en sonda DENUE (omite sonda cortés sin romper ejecución).
5. Timeout simulado en descarga DENUE (lanza RuntimeError controlado sin reintentos agresivos).
6. Valor no numérico inesperado ('ERR_999') en JSON crudo (segrega a cuarentena con conciliación exacta).
"""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.pipeline.integracion import integrar_datos_bronce
from src.pipeline.calidad import PuertaCalidad
from src.denue.extractor_denue import sondear_api_denue_v1, extraer_denue_colima


def test_escenario_1_json_corrupto_unico_va_a_cuarentena_y_falla_claro(tmp_path):
    (tmp_path / "inegi_inpc_raw_corrupto.json").write_text("{json invalido!!!", encoding="utf-8")
    cuar_dir = tmp_path / "cuarentena"
    with pytest.raises(ValueError, match="registros válidos"):
        integrar_datos_bronce(bronze_dir=tmp_path, plata_dir=tmp_path / "plata", cuarentena_dir=cuar_dir)
    df_c = pd.read_parquet(cuar_dir / "cuarentena_integracion.parquet")
    assert len(df_c) == 1
    assert df_c["regla_violada"].iloc[0] == "json_corrupto_bronce"


def test_escenario_1b_json_corrupto_con_archivo_valido_continua(tmp_path):
    (tmp_path / "a_corrupto.json").write_text("{roto", encoding="utf-8")
    payload = {
        "metadata": {"fecha_extraccion_utc": "2026-11-26T00:00:00Z", "fuente": "INEGI"},
        "series": {"910394": {"data": {"Series": [{"OBSERVATIONS": [{"TIME_PERIOD": "2026/02", "OBS_VALUE": "150.5"}]}]}}},
    }
    (tmp_path / "b_valido.json").write_text(json.dumps(payload), encoding="utf-8")
    df_p, df_c, _ = integrar_datos_bronce(bronze_dir=tmp_path, plata_dir=tmp_path / "plata", cuarentena_dir=tmp_path / "cuar")
    assert len(df_p) == 1
    assert len(df_c) == 1
    assert df_c["regla_violada"].iloc[0] == "json_corrupto_bronce"


def test_escenario_2_carpeta_bronce_vacia_lanza_filenotfound(tmp_path):
    with pytest.raises(FileNotFoundError, match="No se encontraron archivos JSON"):
        integrar_datos_bronce(bronze_dir=tmp_path, plata_dir=tmp_path / "plata", cuarentena_dir=tmp_path / "cuar")


def test_escenario_3_columna_ausente_en_puerta_calidad_lanza_valueerror(tmp_path):
    df_incompleto = pd.DataFrame({"fecha": pd.to_datetime(["2026-01-01"]), "cve_serie": ["910394"]})
    puerta = PuertaCalidad(cuarentena_dir=tmp_path / "cuar", reporte_path=tmp_path / "rep.md")
    with pytest.raises(ValueError, match="Columnas obligatorias ausentes"):
        puerta.validar_y_segregar(df_incompleto)


def test_escenario_4_token_ausente_omite_sonda_cortes():
    res = sondear_api_denue_v1("")
    assert res["estado"] == "omitida_sin_token"
    assert "***NO_CONFIGURADO***" in res["url_consulta_enmascarada"]


def test_escenario_5_timeout_simulado_sin_reintentos_agresivos(tmp_path):
    with patch("src.denue.extractor_denue.requests.get", side_effect=requests.exceptions.Timeout("Simulated timeout")) as mock_get, \
         patch("src.denue.extractor_denue.time.sleep"):
        with pytest.raises(RuntimeError, match="Error de red al descargar DENUE Colima"):
            extraer_denue_colima("20261126_000000", bronze_denue_dir=tmp_path)
        # Máximo 2 llamadas (1 sonda opcional si hubiera token + 1 descarga masiva); nunca reintentos en bucle
        assert mock_get.call_count <= 2


def test_escenario_6_valor_no_numerico_inesperado_va_a_cuarentena(tmp_path):
    payload = {
        "metadata": {"fecha_extraccion_utc": "2026-11-26T00:00:00Z", "fuente": "INEGI"},
        "series": {
            "910394": {
                "data": {
                    "Series": [
                        {
                            "OBSERVATIONS": [
                                {"TIME_PERIOD": "2026/01", "OBS_VALUE": "ERR_999"},
                                {"TIME_PERIOD": "2026/02", "OBS_VALUE": "150.5"},
                            ]
                        }
                    ]
                }
            }
        },
    }
    (tmp_path / "inegi_test.json").write_text(json.dumps(payload), encoding="utf-8")
    df_p, df_c, _ = integrar_datos_bronce(bronze_dir=tmp_path, plata_dir=tmp_path / "plata", cuarentena_dir=tmp_path / "cuar")
    assert len(df_p) == 1
    assert len(df_c) == 1
    assert df_c["regla_violada"].iloc[0] == "error_conversion_numerica"
