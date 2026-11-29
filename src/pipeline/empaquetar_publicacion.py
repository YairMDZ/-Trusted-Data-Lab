"""
Empaquetador del Dataset Curado Publicable (Fase 4 — Entrega E3).
Genera publicacion/ con:
- publicacion/completo/   : 5 tablas Oro (CSV + Parquet + .sha256) [INEGI + Banxico; Banxico pendiente de verificación legal]
- publicacion/solo_inegi/ : 5 tablas Oro sin columnas derivadas de Banxico (SP74625 y SF43718) [100% INEGI bajo Libre Uso DOF 27/11/2014]
- publicacion/SHA256SUMS.txt, VERSION, CITATION.cff, LICENSE, README.md, DICCIONARIO_DATOS.md
Nunca incluye datos/plata/denue_colima_plata.* ni campos personales o coordenadas individuales.
"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from typing import List
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ORO_DIR = BASE_DIR / "datos" / "oro"
PUB_DIR = BASE_DIR / "publicacion"

TABLAS_ORO = [
    "matriz_mensual_macro",
    "comparativa_sectores",
    "densidad_comercial_escolar_municipios",
    "densidad_comercial_escolar_localidad",
    "densidad_comercial_escolar_ageb",
]

COLUMNAS_BANXICO = {
    "inpc_subyacente_banxico",
    "var_pct_subyacente_banxico",
    "var_pct_subyacente",
    "z_subyacente_banxico",
    "tipo_cambio_fix_promedio",
    "tipo_cambio_fix_cierre",
    "var_pct_tc_promedio",
    "lag1_var_tc_promedio",
    "z_tc_promedio",
    "tc_disponible",
}

COLUMNAS_PROHIBIDAS_PRIVACIDAD = {
    "latitud", "longitud", "geometry", "nom_estab", "raz_social",
    "telefono", "correoelec", "www", "nom_vial", "numero_ext",
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fp:
        for chunk in iter(lambda: fp.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _guardar_con_hash(df: pd.DataFrame, destino_base: Path, sumario: List[str]) -> None:
    cols_violacion = set(df.columns) & COLUMNAS_PROHIBIDAS_PRIVACIDAD
    if cols_violacion:
        raise RuntimeError(f"Bloqueo de privacidad: columnas prohibidas detectadas en publicación: {cols_violacion}")

    p_pq = destino_base.with_suffix(".parquet")
    p_csv = destino_base.with_suffix(".csv")
    df.to_parquet(p_pq, index=False)
    df.to_csv(p_csv, index=False, encoding="utf-8")

    for p in (p_pq, p_csv):
        digest = _sha256(p)
        rel = p.relative_to(PUB_DIR).as_posix()
        (p.with_suffix(p.suffix + ".sha256")).write_text(f"{digest}  {p.name}\n", encoding="utf-8")
        sumario.append(f"{digest}  {rel}")


def construir_paquete_publicacion() -> None:
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    for sub in ("completo", "solo_inegi"):
        target = PUB_DIR / sub
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True, exist_ok=True)

    sumario_hashes: List[str] = []

    for tabla in TABLAS_ORO:
        df = pd.read_parquet(ORO_DIR / f"{tabla}.parquet")
        # 1. Variante completa (INEGI + Banxico)
        _guardar_con_hash(df, PUB_DIR / "completo" / tabla, sumario_hashes)

        # 2. Variante solo_inegi (sin columnas derivadas de Banxico SP74625 / SF43718)
        cols_quitar = [c for c in df.columns if c in COLUMNAS_BANXICO]
        df_inegi = df.drop(columns=cols_quitar).copy()
        if tabla == "matriz_mensual_macro" and "fuente" in df_inegi.columns:
            df_inegi["fuente"] = "INEGI"
        if tabla == "matriz_mensual_macro" and "archivos_origen_bronce" in df_inegi.columns:
            df_inegi["archivos_origen_bronce"] = df_inegi["archivos_origen_bronce"].astype(str).apply(
                lambda s: ";".join(a for a in s.split(";") if "banxico" not in a.lower())
            )
        _guardar_con_hash(df_inegi, PUB_DIR / "solo_inegi" / tabla, sumario_hashes)

    (PUB_DIR / "SHA256SUMS.txt").write_text("\n".join(sumario_hashes) + "\n", encoding="utf-8")
    (PUB_DIR / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    print(f"Paquete de publicación generado en {PUB_DIR} ({len(sumario_hashes)} archivos de datos + SHA-256).")


if __name__ == "__main__":
    construir_paquete_publicacion()
