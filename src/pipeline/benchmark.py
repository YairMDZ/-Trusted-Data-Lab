"""
Harness reproducible de medición de rendimiento, memoria pico, perfilado cProfile,
reproducibilidad y equivalencia para Trusted Data Lab (Entrega E3).

Uso:
    python src/pipeline/benchmark.py --target <ruta_repo> --runs 5 --out docs/E3/mediciones/linea_base.json --profile docs/E3/mediciones/perfil_linea_base.txt
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import psutil

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Script interno que se ejecuta en un subproceso Python limpio por cada corrida
_CHILD_RUNNER = r"""
import cProfile
import json
import logging
import pstats
import runpy
import sys
import time
from pathlib import Path
import psutil

target_dir = Path(sys.argv[1]).resolve()
profile_out = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "NONE" else None

sys.path.insert(0, str(target_dir))

STAGE_MARKERS = [
    ("[FASE 1]", "integracion"),
    ("[FASE 5]", "calidad"),
    ("[FASE 2]", "limpieza_faltantes"),
    ("[FASE 3]", "limpieza_atipicos"),
    ("[FASE 4]", "transformacion"),
    ("[FASE 6]", "reduccion_oro"),
    ("[FASE E2-GEO]", "geoespacial"),
    ("[FASE E2-LINAJE]", "linaje"),
    ("Pipeline E1 + E2 completado", "_fin"),
]

marks = []
log_counts = {"WARNING": 0, "ERROR": 0, "CRITICAL": 0}

class TimingHandler(logging.Handler):
    def emit(self, record):
        msg = record.getMessage()
        if record.levelname in log_counts:
            log_counts[record.levelname] += 1
        for marker, name in STAGE_MARKERS:
            if marker in msg:
                marks.append((name, time.perf_counter()))
                break

root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)
root_logger.addHandler(TimingHandler())

t0 = time.perf_counter()
exc_info = None
profiler = cProfile.Profile() if profile_out else None

try:
    if profiler:
        profiler.enable()
    runpy.run_path(str(target_dir / "src" / "pipeline" / "run.py"), run_name="__main__")
except SystemExit as se:
    if se.code not in (0, None):
        exc_info = f"SystemExit({se.code})"
except Exception as e:
    exc_info = f"{type(e).__name__}: {e}"
finally:
    if profiler:
        profiler.disable()
        with open(profile_out, "w", encoding="utf-8") as fp:
            ps = pstats.Stats(profiler, stream=fp).sort_stats("cumtime")
            fp.write("=== TOP 35 FUNCIONES POR CUMTIME ===\n")
            ps.print_stats(35)
            fp.write("\n=== TOP 25 FUNCIONES POR TOTTIME ===\n")
            ps.sort_stats("tottime").print_stats(25)

t1 = time.perf_counter()
proc = psutil.Process()
mi = proc.memory_info()
if hasattr(mi, "peak_wset"):
    peak_bytes = mi.peak_wset
    mem_method = "psutil.Process().memory_info().peak_wset (Windows native working set)"
else:
    try:
        import resource
        ru = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak_bytes = ru if sys.platform == "darwin" else ru * 1024
        mem_method = f"resource.getrusage(RUSAGE_SELF).ru_maxrss ({sys.platform} native peak RSS)"
    except Exception:
        peak_bytes = mi.rss
        mem_method = "psutil.Process().memory_info().rss (fallback)"

# Calcular duración por etapa
stage_times = {}
for idx, (name, ts) in enumerate(marks):
    if name == "_fin":
        continue
    next_ts = marks[idx + 1][1] if idx + 1 < len(marks) else t1
    stage_times[name] = round(next_ts - ts, 4)

# Consolidar limpieza (Fases 2 + 3)
if "limpieza_faltantes" in stage_times or "limpieza_atipicos" in stage_times:
    stage_times["limpieza"] = round(
        stage_times.get("limpieza_faltantes", 0.0) + stage_times.get("limpieza_atipicos", 0.0), 4
    )

payload = {
    "total_sec": round(t1 - t0, 4),
    "startup_import_sec": round((marks[0][1] - t0) if marks else 0.0, 4),
    "stages_sec": stage_times,
    "peak_memory_mb": round(peak_bytes / (1024 ** 2), 2),
    "memory_method": mem_method,
    "rss_end_mb": round(mi.rss / (1024 ** 2), 2),
    "log_counts": log_counts,
    "exception": exc_info,
}
print("__BENCHMARK_JSON__" + json.dumps(payload))
"""


def _dir_size_bytes(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())


def _hash_dataframe_analitico(parquet_path: Path) -> str:
    """Hash determinista de contenido analítico ignorando run_id y timestamps de ejecución."""
    df = pd.read_parquet(parquet_path)
    cols_ignorar = {"run_id", "fecha_ingesta", "fecha_cuarentena_utc", "fecha_captura_utc", "fecha_hora_validacion"}
    cols = [c for c in df.columns if c not in cols_ignorar]
    sub = df[cols].copy()
    h = hashlib.sha256()
    h.update("|".join(cols).encode("utf-8"))
    h.update(str(sub.shape).encode("utf-8"))
    # Hash por columnas redondeando flotantes a 9 decimales para estabilidad
    for c in cols:
        if pd.api.types.is_float_dtype(sub[c]):
            vals = sub[c].round(9).fillna(-999999.0).to_numpy().tobytes()
        elif c == "geometry":
            vals = b"|".join(
                v if isinstance(v, (bytes, bytearray)) else str(v).encode("utf-8", errors="replace")
                for v in sub[c].tolist()
            )
        else:
            vals = b"|".join(
                v if isinstance(v, (bytes, bytearray)) else str(v).encode("utf-8", errors="replace")
                for v in sub[c].tolist()
            )
        h.update(vals)
    return h.hexdigest()


def medir_tamanos_salida(target_dir: Path) -> Dict[str, Any]:
    capas = {
        "plata_bytes": _dir_size_bytes(target_dir / "datos" / "plata"),
        "oro_bytes": _dir_size_bytes(target_dir / "datos" / "oro"),
        "cuarentena_bytes": _dir_size_bytes(target_dir / "datos" / "cuarentena"),
        "linaje_bytes": _dir_size_bytes(target_dir / "datos" / "linaje"),
        "figuras_e1_bytes": _dir_size_bytes(target_dir / "docs" / "E1" / "figuras"),
        "figuras_e2_bytes": _dir_size_bytes(target_dir / "docs" / "E2" / "figuras"),
    }
    capas["total_salidas_bytes"] = sum(capas.values())
    capas["total_salidas_mb"] = round(capas["total_salidas_bytes"] / (1024 ** 2), 2)
    return capas


def ejecutar_una_corrida(target_dir: Path, profile_out: Path | None = None) -> Dict[str, Any]:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tf:
        tf.write(_CHILD_RUNNER)
        script_path = Path(tf.name)
    try:
        args = [
            sys.executable,
            str(script_path),
            str(target_dir.resolve()),
            str(profile_out.resolve()) if profile_out else "NONE",
        ]
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        res = subprocess.run(
            args,
            cwd=str(target_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        marker = "__BENCHMARK_JSON__"
        for line in reversed(res.stdout.splitlines()):
            if line.startswith(marker):
                data = json.loads(line[len(marker):])
                data["returncode"] = res.returncode
                return data
        raise RuntimeError(f"No se encontró marcador de benchmark. rc={res.returncode}\nSTDERR:\n{res.stderr[-1000:]}")
    finally:
        script_path.unlink(missing_ok=True)


def _resumir_lista(valores: List[float]) -> Dict[str, float]:
    return {
        "mediana": round(statistics.median(valores), 4),
        "min": round(min(valores), 4),
        "max": round(max(valores), 4),
        "media": round(statistics.mean(valores), 4),
    }


def ejecutar_benchmark(
    target_dir: Path,
    runs: int = 5,
    out_json: Path | None = None,
    profile_out: Path | None = None,
    etiqueta: str = "medicion",
) -> Dict[str, Any]:
    corridas = []
    hashes_corrida_1 = {}
    hashes_corrida_2 = {}

    tablas_repro = [
        "datos/plata/tabla_plata_long.parquet",
        "datos/plata/tabla_plata_enriquecida.parquet",
        "datos/plata/denue_colima_plata.parquet",
        "datos/oro/matriz_mensual_macro.parquet",
        "datos/oro/comparativa_sectores.parquet",
        "datos/oro/densidad_comercial_escolar_municipios.parquet",
        "datos/oro/densidad_comercial_escolar_localidad.parquet",
        "datos/oro/densidad_comercial_escolar_ageb.parquet",
        "datos/cuarentena/cuarentena_total.parquet",
        "datos/cuarentena/cuarentena_denue.parquet",
    ]

    for i in range(1, runs + 1):
        print(f"[{etiqueta}] Ejecutando corrida {i}/{runs} en {target_dir.name}...", flush=True)
        r = ejecutar_una_corrida(target_dir, profile_out=None)
        r["run_index"] = i
        corridas.append(r)
        print(
            f"   -> total={r['total_sec']:.2f}s | peak_ram={r['peak_memory_mb']:.1f}MB | "
            f"warn={r['log_counts']['WARNING']} | err={r['log_counts']['ERROR']} | exc={r['exception']}",
            flush=True,
        )
        if i == 1:
            for t in tablas_repro:
                p = target_dir / t
                if p.exists():
                    hashes_corrida_1[t] = _hash_dataframe_analitico(p)
        elif i == 2:
            for t in tablas_repro:
                p = target_dir / t
                if p.exists():
                    hashes_corrida_2[t] = _hash_dataframe_analitico(p)

    # Perfilado en una corrida separada para no contaminar tiempos
    if profile_out is not None:
        profile_out.parent.mkdir(parents=True, exist_ok=True)
        print(f"[{etiqueta}] Ejecutando corrida de perfilado cProfile -> {profile_out.name}...", flush=True)
        ejecutar_una_corrida(target_dir, profile_out=profile_out)

    # Agregar estadísticas
    totales = [c["total_sec"] for c in corridas]
    mems = [c["peak_memory_mb"] for c in corridas]
    all_stages = sorted({k for c in corridas for k in c["stages_sec"].keys()})
    resumen_etapas = {
        st: _resumir_lista([c["stages_sec"].get(st, 0.0) for c in corridas])
        for st in all_stages
    }

    reproducibilidad = {
        t: (hashes_corrida_1.get(t) == hashes_corrida_2.get(t))
        for t in hashes_corrida_1
    }

    vm = psutil.virtual_memory()
    reporte = {
        "etiqueta": etiqueta,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "target_dir": str(target_dir),
        "n_corridas": runs,
        "maquina": {
            "os": platform.platform(),
            "cpu": platform.processor(),
            "cores_fisicos": psutil.cpu_count(logical=False),
            "cores_logicos": psutil.cpu_count(logical=True),
            "ram_total_gb": round(vm.total / (1024 ** 3), 2),
            "python": platform.python_version(),
            "metodo_memoria": corridas[0].get("memory_method", "psutil/resource native peak"),
        },
        "resumen": {
            "tiempo_total_sec": _resumir_lista(totales),
            "memoria_pico_mb": _resumir_lista(mems),
            "etapas_sec": resumen_etapas,
            "warnings_por_corrida": [c["log_counts"]["WARNING"] for c in corridas],
            "errores_por_corrida": [c["log_counts"]["ERROR"] for c in corridas],
            "excepciones": [c["exception"] for c in corridas],
        },
        "tamanos_salida": medir_tamanos_salida(target_dir),
        "reproducibilidad_2_corridas": {
            "todas_identicas": all(reproducibilidad.values()) if reproducibilidad else False,
            "detalle": reproducibilidad,
            "nota": "Comparación de contenido analítico en Parquet (excluyendo run_id y timestamps de ejecución).",
        },
        "corridas": corridas,
    }

    if out_json is not None:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{etiqueta}] Resultados guardados en: {out_json}", flush=True)

    return reporte


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark reproducible del pipeline Trusted Data Lab.")
    parser.add_argument("--target", type=Path, default=BASE_DIR, help="Directorio del repositorio a medir")
    parser.add_argument("--runs", type=int, default=5, help="Número de corridas (mínimo 5)")
    parser.add_argument("--out", type=Path, default=None, help="Archivo JSON de salida")
    parser.add_argument("--profile", type=Path, default=None, help="Archivo TXT para volcar cProfile")
    parser.add_argument("--label", default="medicion", help="Etiqueta de la medición")
    args = parser.parse_args()
    ejecutar_benchmark(args.target, runs=args.runs, out_json=args.out, profile_out=args.profile, etiqueta=args.label)


if __name__ == "__main__":
    main()
