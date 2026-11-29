"""
Verificador automático de equivalencia entre salidas de línea base y salidas optimizadas.
Comprueba que las tablas de Plata, Oro y Cuarentena conserven exactamente las mismas
filas, columnas y valores analíticos (tolerancia explícita atol=1e-9 para punto flotante).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List
import numpy as np
import pandas as pd

TABLAS_VERIFICAR = [
    "datos/plata/tabla_plata_long.parquet",
    "datos/plata/tabla_plata_enriquecida.parquet",
    "datos/plata/tipo_cambio_mensual.parquet",
    "datos/plata/denue_colima_plata.parquet",
    "datos/oro/matriz_mensual_macro.parquet",
    "datos/oro/comparativa_sectores.parquet",
    "datos/oro/densidad_comercial_escolar_municipios.parquet",
    "datos/oro/densidad_comercial_escolar_localidad.parquet",
    "datos/oro/densidad_comercial_escolar_ageb.parquet",
    "datos/cuarentena/cuarentena_total.parquet",
    "datos/cuarentena/cuarentena_denue.parquet",
]

COLS_METADATO_EJECUCION = {
    "run_id",
    "fecha_hora_validacion",
    "fecha_ingesta",
    "fecha_captura_utc",
    "fecha_cuarentena_utc",
}


def comparar_tablas(
    base_dir: Path,
    opt_dir: Path,
    atol: float = 1e-9,
    rtol: float = 1e-9,
) -> Dict[str, Any]:
    resultados: List[Dict[str, Any]] = []
    todo_ok = True

    for rel in TABLAS_VERIFICAR:
        p_base = base_dir / rel
        p_opt = opt_dir / rel
        if not p_base.exists() or not p_opt.exists():
            todo_ok = False
            resultados.append({"tabla": rel, "equivalente": False, "motivo": "Archivo faltante"})
            continue

        df_b = pd.read_parquet(p_base)
        df_o = pd.read_parquet(p_opt)

        if df_b.shape != df_o.shape:
            todo_ok = False
            resultados.append({
                "tabla": rel,
                "equivalente": False,
                "motivo": f"Shape distinto: base={df_b.shape} vs opt={df_o.shape}",
            })
            continue

        if list(df_b.columns) != list(df_o.columns):
            todo_ok = False
            resultados.append({
                "tabla": rel,
                "equivalente": False,
                "motivo": "Orden o nombres de columnas distintos",
            })
            continue

        cols_check = [c for c in df_b.columns if c not in COLS_METADATO_EJECUCION]
        diff_cols = []
        max_abs_diff = 0.0

        for c in cols_check:
            sb = df_b[c]
            so = df_o[c]
            if pd.api.types.is_float_dtype(sb) or pd.api.types.is_float_dtype(so):
                ab = sb.to_numpy(dtype=np.float64, na_value=np.nan)
                ao = so.to_numpy(dtype=np.float64, na_value=np.nan)
                if not np.allclose(ab, ao, rtol=rtol, atol=atol, equal_nan=True):
                    diff_cols.append(c)
                else:
                    valid = ~np.isnan(ab) & ~np.isnan(ao)
                    if np.any(valid):
                        max_abs_diff = max(max_abs_diff, float(np.max(np.abs(ab[valid] - ao[valid]))))
            elif c == "geometry":
                if sb.tolist() != so.tolist():
                    diff_cols.append(c)
            else:
                if not sb.fillna("__NA__").astype(str).equals(so.fillna("__NA__").astype(str)):
                    diff_cols.append(c)

        eq = len(diff_cols) == 0
        if not eq:
            todo_ok = False
        resultados.append({
            "tabla": rel,
            "equivalente": eq,
            "filas": int(df_o.shape[0]),
            "columnas": int(df_o.shape[1]),
            "max_abs_diff_float": max_abs_diff,
            "cols_con_diferencias": diff_cols,
        })

    return {
        "todas_equivalentes": todo_ok,
        "atol": atol,
        "rtol": rtol,
        "detalle": resultados,
    }


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 3:
        print("Uso: python src/pipeline/equivalencia.py <dir_base> <dir_opt>")
        sys.exit(2)
    rep = comparar_tablas(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    sys.exit(0 if rep["todas_equivalentes"] else 1)
