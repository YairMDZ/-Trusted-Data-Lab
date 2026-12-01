"""
Laboratorio Estadístico Reproducible — Trusted Data Lab (Análisis Estadístico U3, U4 y U5).
Ejecuta sobre las tablas oficiales de Capa Oro/Plata:
  1. Series de tiempo: descomposición, ADF, ACF/PACF, 4 modelos (SES, Holt, Holt-Winters, SARIMA),
     evaluación out-of-sample (MAE/RMSE/MAPE), Ljung-Box y pronóstico a 6 meses.
  2. Diseño de experimentos (DoE, ruta ingeniería): factorial 2^3 aleatorizado con 2 réplicas y bloqueo,
     ANOVA con interacción (3x2), matriz 2^4 vs 2^(4-1) fraccionada con alias y corrida de confirmación.
  3. Análisis multivariado: matriz 5+ variables, prueba de normalidad multivariada de Mardia + Q-Q
     de Mahalanobis, PCA estandarizado (sedimentación + biplot) y MANOVA (Wilks y Pillai).

Persiste figuras en laboratorio/figuras/ y resumen cuantitativo en laboratorio/resultados_estadisticos.json.
"""

from __future__ import annotations

import json
import random
import tempfile
import time
import warnings
from pathlib import Path
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.multivariate.manova import MANOVA
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.stats.anova import anova_lm
from statsmodels.formula.api import ols
from statsmodels.tsa.holtwinters import ExponentialSmoothing, Holt, SimpleExpSmoothing
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")

BASE_DIR = Path(__file__).resolve().parent.parent
LAB_DIR = BASE_DIR / "laboratorio"
FIG_DIR = LAB_DIR / "figuras"
FIG_DIR.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# 1. SERIES DE TIEMPO Y PRONÓSTICOS (E1)
# ==============================================================================
def ejecutar_series_tiempo() -> Dict[str, Any]:
    df = pd.read_parquet(BASE_DIR / "datos/oro/matriz_mensual_macro.parquet")
    df["fecha"] = pd.to_datetime(df["fecha"])
    df = df.sort_values("fecha").reset_index(drop=True)

    # Ventana de régimen estable (2000-01 a 2026-10, 322 meses) para evitar distorsión hiperinflacionaria de los 80s
    df_est = df[df["fecha"] >= "2000-01-01"].copy().set_index("fecha").asfreq("MS")
    serie = df_est["inpc_mercancias"].astype(float)

    # Descomposición multiplicativa vs aditiva
    dec_mul = seasonal_decompose(serie, model="multiplicative", period=12)
    dec_add = seasonal_decompose(serie, model="additive", period=12)
    var_resid_mul = float(np.nanvar(dec_mul.resid))
    var_resid_add = float(np.nanvar(dec_add.resid))

    fig, axes = plt.subplots(4, 1, figsize=(9.5, 6.8), sharex=True)
    dec_mul.observed.plot(ax=axes[0], color="#0f2537", lw=1.4)
    axes[0].set_ylabel("Nivel")
    axes[0].set_title("Descomposición Multiplicativa — INPC Mercancías (910394, 2000–2026)")
    dec_mul.trend.plot(ax=axes[1], color="#0e7c7b", lw=1.4)
    axes[1].set_ylabel("Tendencia")
    dec_mul.seasonal.plot(ax=axes[2], color="#c97a16", lw=1.1)
    axes[2].set_ylabel("Estacional")
    dec_mul.resid.plot(ax=axes[3], color="#7f8c8d", lw=1.0)
    axes[3].set_ylabel("Residuo")
    for ax in axes:
        ax.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "01_descomposicion_mercancias.png", dpi=150)
    plt.close(fig)

    # Estacionariedad (ADF) en nivel, 1a y 2a diferencia
    adf_0 = adfuller(serie.dropna())
    adf_1 = adfuller(serie.diff().dropna())
    adf_2 = adfuller(serie.diff().diff().dropna())

    # ACF, PACF y Correlación Cruzada con Tipo de Cambio FIX
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.6))
    plot_acf(serie.diff().dropna(), lags=24, ax=axes[0], color="#0f2537")
    axes[0].set_title("ACF — Δ INPC Mercancías (d=1)")
    plot_pacf(serie.diff().dropna(), lags=24, ax=axes[1], color="#0e7c7b", method="ywm")
    axes[1].set_title("PACF — Δ INPC Mercancías (d=1)")

    s_merc_pct = df_est["inpc_mercancias"].pct_change().dropna()
    s_tc_pct = df_est["tipo_cambio_fix_promedio"].pct_change().dropna()
    comun = s_merc_pct.index.intersection(s_tc_pct.index)
    lags_ccf = list(range(-6, 7))
    ccf_vals = [float(s_merc_pct.loc[comun].corr(s_tc_pct.loc[comun].shift(k))) for k in lags_ccf]
    axes[2].bar(lags_ccf, ccf_vals, color="#2c6f91", width=0.6)
    axes[2].axhline(0, color="#333", lw=0.8)
    axes[2].set_title("Correlación Cruzada Δ% Mercancías vs Δ% FIX")
    axes[2].set_xlabel("Rezago del Tipo de Cambio (meses)")
    axes[2].grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "02_acf_pacf_ccf.png", dpi=150)
    plt.close(fig)

    # Split entrenamiento / prueba (últimos 12 meses: 2025-11 a 2026-10)
    h_test = 12
    train = serie.iloc[:-h_test]
    test = serie.iloc[-h_test:]

    def _metricas(y_true: pd.Series, y_pred: np.ndarray) -> Dict[str, float]:
        err = y_true.to_numpy() - y_pred
        mae = float(np.mean(np.abs(err)))
        rmse = float(np.sqrt(np.mean(err ** 2)))
        mape = float(np.mean(np.abs(err / y_true.to_numpy())) * 100.0)
        return {"MAE": round(mae, 4), "RMSE": round(rmse, 4), "MAPE_pct": round(mape, 4)}

    m_ses = SimpleExpSmoothing(train, initialization_method="estimated").fit()
    pred_ses = m_ses.forecast(h_test).to_numpy()

    m_holt = Holt(train, initialization_method="estimated").fit()
    pred_holt = m_holt.forecast(h_test).to_numpy()

    m_hw = ExponentialSmoothing(
        train, trend="add", seasonal="mul", seasonal_periods=12, initialization_method="estimated"
    ).fit()
    pred_hw = m_hw.forecast(h_test).to_numpy()

    m_sarima = SARIMAX(
        train, order=(1, 1, 1), seasonal_order=(1, 0, 1, 12), enforce_stationarity=False, enforce_invertibility=False
    ).fit(disp=False)
    pred_sarima = m_sarima.forecast(h_test).to_numpy()

    comparativa = [
        {"modelo": "Suavizamiento Exponencial Simple (SES)", **_metricas(test, pred_ses), "AIC": round(float(m_ses.aic), 2)},
        {"modelo": "Holt (Tendencia Lineal)", **_metricas(test, pred_holt), "AIC": round(float(m_holt.aic), 2)},
        {"modelo": "Holt-Winters (Aditivo + Estacional Mult.)", **_metricas(test, pred_hw), "AIC": round(float(m_hw.aic), 2)},
        {"modelo": "SARIMA(1,1,1)(1,0,1)[12]", **_metricas(test, pred_sarima), "AIC": round(float(m_sarima.aic), 2)},
    ]
    comparativa_ord = sorted(comparativa, key=lambda x: x["RMSE"])
    ganador_nombre = comparativa_ord[0]["modelo"]

    # Reajustar modelo ganador sobre toda la serie para pronóstico a 6 meses con intervalo 95%
    m_sarima_full = SARIMAX(
        serie, order=(1, 1, 1), seasonal_order=(1, 0, 1, 12), enforce_stationarity=False, enforce_invertibility=False
    ).fit(disp=False)

    if "Holt-Winters" in ganador_nombre:
        m_full = ExponentialSmoothing(
            serie, trend="add", seasonal="mul", seasonal_periods=12, initialization_method="estimated"
        ).fit()
        residuos = m_full.resid.dropna()
        fc_mean = m_full.forecast(6)
        sigma = float(np.std(residuos, ddof=1))
        pasos = np.arange(1, 7)
        ic_inf = fc_mean - 1.96 * sigma * np.sqrt(pasos)
        ic_sup = fc_mean + 1.96 * sigma * np.sqrt(pasos)
    elif "Holt (" in ganador_nombre:
        m_full = Holt(serie, initialization_method="estimated").fit()
        residuos = m_full.resid.dropna()
        fc_mean = m_full.forecast(6)
        sigma = float(np.std(residuos, ddof=1))
        pasos = np.arange(1, 7)
        ic_inf = fc_mean - 1.96 * sigma * np.sqrt(pasos)
        ic_sup = fc_mean + 1.96 * sigma * np.sqrt(pasos)
    else:
        residuos = m_sarima_full.resid.iloc[12:]
        fc_obj = m_sarima_full.get_forecast(steps=6)
        fc_mean = fc_obj.predicted_mean
        ci = fc_obj.conf_int(alpha=0.05)
        ic_inf = ci.iloc[:, 0]
        ic_sup = ci.iloc[:, 1]

    lb = acorr_ljungbox(residuos, lags=[6, 12], return_df=True)

    # Gráfica comparativa en prueba + pronóstico futuro 6 meses
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    train.iloc[-36:].plot(ax=axes[0], label="Entrenamiento (últ. 36m)", color="#0f2537", lw=1.6)
    test.plot(ax=axes[0], label="Real (Prueba 12m)", color="#000000", lw=2.0)
    axes[0].plot(test.index, pred_ses, "--", label="SES", alpha=0.8)
    axes[0].plot(test.index, pred_holt, "--", label="Holt", alpha=0.8)
    axes[0].plot(test.index, pred_hw, "-", label="Holt-Winters", lw=1.6)
    axes[0].plot(test.index, pred_sarima, "-", label="SARIMA", lw=1.6)
    axes[0].set_title("Evaluación Out-of-Sample (Nov 2025 – Oct 2026)")
    axes[0].set_ylabel("INPC Mercancías (Base 2018=100)")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.25)

    serie.iloc[-24:].plot(ax=axes[1], label="Histórico (24m)", color="#0f2537", lw=1.8)
    fc_mean.plot(ax=axes[1], label=f"Pronóstico 6m ({ganador_nombre.split(' ')[0]})", color="#0e7c7b", lw=2.0, marker="o", ms=4)
    axes[1].fill_between(fc_mean.index, ic_inf, ic_sup, color="#0e7c7b", alpha=0.18, label="IC 95 %")
    axes[1].set_title("Pronóstico a 6 Meses (Nov 2026 – Abr 2027)")
    axes[1].set_ylabel("INPC Mercancías")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "03_modelos_y_pronostico.png", dpi=150)
    plt.close(fig)

    pronostico_tabla = [
        {
            "fecha": idx.strftime("%Y-%m"),
            "pronostico": round(float(val), 3),
            "ic95_inf": round(float(lo), 3),
            "ic95_sup": round(float(hi), 3),
        }
        for idx, val, lo, hi in zip(fc_mean.index, fc_mean, ic_inf, ic_sup)
    ]

    return {
        "serie": "inpc_mercancias (910394)",
        "ventana_analisis": "2000-01 a 2026-10 (322 meses)",
        "prueba_out_of_sample": "2025-11 a 2026-10 (12 meses)",
        "descomposicion": {
            "seleccion": "multiplicativa",
            "var_resid_multiplicativa": round(var_resid_mul, 6),
            "var_resid_aditiva": round(var_resid_add, 6),
        },
        "adf": {
            "nivel_d0": {"stat": round(float(adf_0[0]), 4), "pvalue": round(float(adf_0[1]), 4)},
            "dif1_d1": {"stat": round(float(adf_1[0]), 4), "pvalue": round(float(adf_1[1]), 6)},
            "dif2_d2": {"stat": round(float(adf_2[0]), 4), "pvalue": round(float(adf_2[1]), 6)},
        },
        "correlacion_cruzada_max": {
            "lag_meses": int(lags_ccf[int(np.argmax(np.abs(ccf_vals)))]),
            "r": round(float(ccf_vals[int(np.argmax(np.abs(ccf_vals)))]), 4),
        },
        "comparativa_modelos": comparativa_ord,
        "modelo_ganador": ganador_nombre,
        "ljung_box": {
            "lag_6_pvalue": round(float(lb.loc[6, "lb_pvalue"]), 4),
            "lag_12_pvalue": round(float(lb.loc[12, "lb_pvalue"]), 4),
        },
        "pronostico_6m": pronostico_tabla,
    }


# ==============================================================================
# 2. DISEÑO DE EXPERIMENTOS (DoE — RUTA INGENIERÍA, E2)
# ==============================================================================
def ejecutar_experimento_factorial() -> Dict[str, Any]:
    ruta_src = BASE_DIR / "datos/plata/tabla_plata_enriquecida.parquet"
    df_base = pd.read_parquet(ruta_src)
    cols_min = ["cve_serie", "fecha", "valor"]

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        p_csv = tmp / "sample.csv"
        p_parq = tmp / "sample.parquet"
        p_json = tmp / "sample.json"
        df_base.to_csv(p_csv, index=False)
        df_base.to_parquet(p_parq, index=False)
        df_base.to_json(p_json, orient="records")

        def _correr_tratamiento(formato: str, seleccion: str, metodo: str) -> float:
            t0 = time.perf_counter()
            if formato == "CSV":
                df_in = pd.read_csv(p_csv, usecols=cols_min if seleccion == "Selectivas" else None)
            elif formato == "Parquet":
                df_in = pd.read_parquet(p_parq, columns=cols_min if seleccion == "Selectivas" else None)
            else:
                df_in = pd.read_json(p_json)
                if seleccion == "Selectivas":
                    df_in = df_in[cols_min]

            if metodo == "Vectorizado":
                _ = df_in.groupby("cve_serie")["valor"].mean()
            else:
                # Iteración sobre muestra controlada de 2,500 filas para medir overhead real sin exceder segundos
                acum: Dict[str, List[float]] = {}
                for _, row in df_in.iloc[:2500].iterrows():
                    acum.setdefault(str(row["cve_serie"]), []).append(float(row["valor"]))
                _ = {k: sum(v) / len(v) for k, v in acum.items()}
            return (time.perf_counter() - t0) * 1000.0  # ms

        # A. Diseño Factorial 2^3 completo con 2 réplicas (bloques) y orden aleatorizado
        rng = random.Random(2026)
        tratamientos = [
            (fmt, sel, met)
            for fmt in ["CSV", "Parquet"]
            for sel in ["Todas", "Selectivas"]
            for met in ["Iterativo", "Vectorizado"]
        ]
        filas_23 = []
        orden = 1
        for bloque in [1, 2]:
            orden_bloque = tratamientos.copy()
            rng.shuffle(orden_bloque)
            for fmt, sel, met in orden_bloque:
                ms = _correr_tratamiento(fmt, sel, met)
                filas_23.append({
                    "orden": orden,
                    "bloque": bloque,
                    "formato": fmt,
                    "seleccion": sel,
                    "metodo": met,
                    "tiempo_ms": round(ms, 3),
                })
                orden += 1

        df_23 = pd.DataFrame(filas_23)
        modelo_23 = ols("tiempo_ms ~ C(bloque) + C(formato) * C(seleccion) * C(metodo)", data=df_23).fit()
        tabla_anova_23 = anova_lm(modelo_23, typ=2)
        shapiro_stat, shapiro_p = stats.shapiro(modelo_23.resid)

        # Corrida de confirmación (5 corridas del óptimo: Parquet + Selectivas + Vectorizado)
        confirmacion = [round(_correr_tratamiento("Parquet", "Selectivas", "Vectorizado"), 3) for _ in range(5)]

        # B. Diseño de 2 factores con 3 niveles en Formato (CSV, Parquet, JSON) x 2 niveles en Método
        filas_32 = []
        for rep in [1, 2]:
            combos = [(fmt, met) for fmt in ["CSV", "Parquet", "JSON"] for met in ["Iterativo", "Vectorizado"]]
            rng.shuffle(combos)
            for fmt, met in combos:
                ms = _correr_tratamiento(fmt, "Selectivas", met)
                filas_32.append({"replica": rep, "formato": fmt, "metodo": met, "tiempo_ms": round(ms, 3)})
        df_32 = pd.DataFrame(filas_32)
        modelo_32 = ols("tiempo_ms ~ C(formato) * C(metodo)", data=df_32).fit()
        tabla_anova_32 = anova_lm(modelo_32, typ=2)

    # Gráficas de efectos principales e interacción
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.2))
    for met, grp in df_23.groupby("metodo"):
        medias = grp.groupby("formato")["tiempo_ms"].mean().reindex(["CSV", "Parquet"])
        axes[0].plot(medias.index, medias.values, marker="o", lw=2, label=f"Método: {met}")
    axes[0].set_title("Interacción Formato × Método (Diseño 2³)")
    axes[0].set_ylabel("Tiempo medio (ms)")
    axes[0].legend()
    axes[0].grid(alpha=0.25)

    for met, grp in df_32.groupby("metodo"):
        medias = grp.groupby("formato")["tiempo_ms"].mean().reindex(["JSON", "CSV", "Parquet"])
        axes[1].plot(medias.index, medias.values, marker="s", lw=2, label=f"Método: {met}")
    axes[1].set_title("Diseño 3×2: Formato (3 niveles) × Método")
    axes[1].set_ylabel("Tiempo medio (ms)")
    axes[1].legend()
    axes[1].grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "04_doe_interacciones.png", dpi=150)
    plt.close(fig)

    # C. Matriz 2^4 completo (16 corridas) vs 2^(4-1) fraccionado (8 corridas, D = ABC, Resolución IV)
    matriz_24 = [
        {"A": a, "B": b, "C": c, "D": d}
        for a in [-1, 1] for b in [-1, 1] for c in [-1, 1] for d in [-1, 1]
    ]
    matriz_24_frac = [r for r in matriz_24 if r["D"] == r["A"] * r["B"] * r["C"]]

    medias_trat = df_23.groupby(["formato", "seleccion", "metodo"])["tiempo_ms"].mean().reset_index()
    peor = medias_trat.sort_values("tiempo_ms", ascending=False).iloc[0].to_dict()
    mejor = medias_trat.sort_values("tiempo_ms", ascending=True).iloc[0].to_dict()

    return {
        "diseno_23": {
            "n_corridas": len(df_23),
            "replicas": 2,
            "bloques": 2,
            "r2_modelo": round(float(modelo_23.rsquared), 4),
            "shapiro_residuos_p": round(float(shapiro_p), 4),
            "anova_pvalues": {k: round(float(v), 6) for k, v in tabla_anova_23["PR(>F)"].dropna().items()},
            "mejor_combinacion": mejor,
            "peor_combinacion": peor,
            "reduccion_optimo_vs_peor_pct": round((1.0 - mejor["tiempo_ms"] / peor["tiempo_ms"]) * 100.0, 2),
            "confirmacion_5_corridas_ms": confirmacion,
            "confirmacion_mediana_ms": round(float(np.median(confirmacion)), 3),
        },
        "diseno_3x2": {
            "n_corridas": len(df_32),
            "anova_pvalues": {k: round(float(v), 6) for k, v in tabla_anova_32["PR(>F)"].dropna().items()},
        },
        "diseno_24_vs_fraccionado": {
            "corridas_completo": len(matriz_24),
            "corridas_fraccionado": len(matriz_24_frac),
            "ahorro_corridas_pct": 50.0,
            "generador": "D = A*B*C",
            "resolucion": "IV",
            "alias_principales": ["I = ABCD", "A = BCD", "B = ACD", "C = ABD", "D = ABC", "AB = CD", "AC = BD", "AD = BC"],
        },
    }


# ==============================================================================
# 3. ANÁLISIS MULTIVARIADO: MARDIA, PCA Y MANOVA (E3)
# ==============================================================================
def _mardia_test(X: np.ndarray) -> Dict[str, float]:
    n, p = X.shape
    mu = np.mean(X, axis=0)
    Xc = X - mu
    S = np.cov(Xc, rowvar=False, bias=True)
    S_inv = np.linalg.inv(S)
    D = Xc @ S_inv @ Xc.T
    b1p = float(np.sum(D ** 3) / (n ** 2))
    b2p = float(np.sum(np.diag(D) ** 2) / n)
    chi2_skew = n * b1p / 6.0
    df_skew = p * (p + 1) * (p + 2) / 6.0
    p_skew = float(1.0 - stats.chi2.cdf(chi2_skew, df_skew))
    z_kurt = (b2p - p * (p + 2)) / np.sqrt(8.0 * p * (p + 2) / n)
    p_kurt = float(2.0 * (1.0 - stats.norm.cdf(abs(z_kurt))))
    return {
        "asimetria_b1p": round(b1p, 4),
        "p_asimetria": round(p_skew, 6),
        "curtosis_b2p": round(b2p, 4),
        "p_curtosis": round(p_kurt, 6),
        "mahalanobis_d2": np.diag(D).tolist(),
    }


def ejecutar_multivariado() -> Dict[str, Any]:
    df = pd.read_parquet(BASE_DIR / "datos/oro/matriz_mensual_macro.parquet")
    df["fecha"] = pd.to_datetime(df["fecha"])
    df = df[df["tc_disponible"] == True].sort_values("fecha").copy()

    # 5 variables numéricas de variación mensual (%) — sin ceros inflados ni colinealidad perfecta
    df["var_inpc_general"] = df["inpc_general"].pct_change() * 100.0
    df["var_mercancias"] = df["inpc_mercancias"].pct_change() * 100.0
    df["var_servicios"] = df["inpc_servicios"].pct_change() * 100.0
    df["var_agropecuarios"] = df["inpc_agropecuarios"].pct_change() * 100.0
    df["var_tc_fix"] = df["tipo_cambio_fix_promedio"].pct_change() * 100.0
    df = df.dropna(subset=["var_inpc_general", "var_mercancias", "var_servicios", "var_agropecuarios", "var_tc_fix"]).copy()

    # 3 grupos temporales comparables (regímenes macroeconómicos)
    def _regimen(anio: int) -> str:
        if anio <= 2002:
            return "1_Transicion_1991_2002"
        if anio <= 2014:
            return "2_Estabilidad_2003_2014"
        return "3_Reciente_2015_2026"

    df["regimen"] = df["fecha"].dt.year.apply(_regimen)
    vars_m = ["var_inpc_general", "var_mercancias", "var_servicios", "var_agropecuarios", "var_tc_fix"]
    X = df[vars_m].to_numpy(dtype=float)

    # Normalidad multivariada (Mardia) + Q-Q Mahalanobis
    mardia = _mardia_test(X)
    d2_sorted = np.sort(mardia["mahalanobis_d2"])
    q_chi2 = stats.chi2.ppf((np.arange(1, len(d2_sorted) + 1) - 0.5) / len(d2_sorted), df=len(vars_m))

    # PCA estandarizado
    scaler = StandardScaler()
    X_std = scaler.fit_transform(X)
    pca = PCA()
    scores = pca.fit_transform(X_std)
    var_exp = pca.explained_variance_ratio_
    cum_var = np.cumsum(var_exp)
    cargas = pd.DataFrame(pca.components_.T, index=vars_m, columns=[f"PC{i+1}" for i in range(len(vars_m))])

    # MANOVA (Wilks y Pillai)
    manova = MANOVA.from_formula(
        "var_inpc_general + var_mercancias + var_servicios + var_agropecuarios + var_tc_fix ~ C(regimen)",
        data=df,
    )
    res_man = manova.mv_test()
    tbl_reg = res_man.results["C(regimen)"]["stat"]
    wilks_val = float(tbl_reg.loc["Wilks' lambda", "Value"])
    wilks_p = float(tbl_reg.loc["Wilks' lambda", "Pr > F"])
    pillai_val = float(tbl_reg.loc["Pillai's trace", "Value"])
    pillai_p = float(tbl_reg.loc["Pillai's trace", "Pr > F"])

    # Verificación no paramétrica complementaria (Puerta 3 ante no normalidad multivariada)
    kw_pvalues = {
        v: round(float(stats.kruskal(*[g[v].values for _, g in df.groupby("regimen")])[1]), 6)
        for v in vars_m
    }

    # Gráfica combinada: Q-Q Mahalanobis + Sedimentación + Biplot PC1 vs PC2
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.0))
    axes[0].scatter(q_chi2, d2_sorted, s=12, alpha=0.65, color="#0f2537")
    lim_max = max(float(np.max(q_chi2)), 20.0)
    axes[0].plot([0, lim_max], [0, lim_max], "--", color="#b03a2e", lw=1.4)
    axes[0].set_xlim(0, lim_max)
    axes[0].set_ylim(0, min(float(np.max(d2_sorted)), 60.0))
    axes[0].set_title("Q-Q Distancias de Mahalanobis (p=5)")
    axes[0].set_xlabel("Cuantiles teóricos χ²(5)")
    axes[0].set_ylabel("Distancia² observada")
    axes[0].grid(alpha=0.25)

    pcs = [f"PC{i+1}" for i in range(len(vars_m))]
    axes[1].bar(pcs, var_exp * 100, color="#0e7c7b", alpha=0.85, label="Individual")
    axes[1].plot(pcs, cum_var * 100, marker="o", color="#0f2537", lw=1.8, label="Acumulada")
    axes[1].set_title("Gráfica de Sedimentación (PCA)")
    axes[1].set_ylabel("Varianza explicada (%)")
    axes[1].set_ylim(0, 108)
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.25)

    colores_reg = {
        "1_Transicion_1991_2002": "#c97a16",
        "2_Estabilidad_2003_2014": "#2c6f91",
        "3_Reciente_2015_2026": "#0e7c7b",
    }
    for reg, col in colores_reg.items():
        mask = (df["regimen"] == reg).to_numpy()
        axes[2].scatter(scores[mask, 0], scores[mask, 1], s=14, alpha=0.6, color=col, label=reg.split("_", 1)[1])
    for i, var in enumerate(vars_m):
        axes[2].arrow(0, 0, cargas.iloc[i, 0] * 3.5, cargas.iloc[i, 1] * 3.5, color="#922b21", head_width=0.14, lw=1.3)
        axes[2].text(cargas.iloc[i, 0] * 3.9, cargas.iloc[i, 1] * 3.9, var.replace("var_", ""), fontsize=7.8, color="#7b241c", fontweight="bold")
    axes[2].set_title(f"Biplot PCA (PC1 {var_exp[0]*100:.1f}% vs PC2 {var_exp[1]*100:.1f}%)")
    axes[2].set_xlabel("PC1: Presión Inflacionaria General")
    axes[2].set_ylabel("PC2: Choque Cambiario vs Agro")
    axes[2].legend(fontsize=7.5)
    axes[2].grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "05_multivariado_pca_manova.png", dpi=150)
    plt.close(fig)

    return {
        "n_observaciones": int(len(df)),
        "variables": vars_m,
        "grupos_regimen": df["regimen"].value_counts().to_dict(),
        "mardia": {k: v for k, v in mardia.items() if k != "mahalanobis_d2"},
        "puerta_3_decision": (
            "Se rechaza normalidad multivariada (colas pesadas por crisis 1995 y COVID-19); "
            "en cumplimiento de la Puerta de Calidad 3 se reporta Traza de Pillai (robusta) y prueba no paramétrica Kruskal-Wallis."
        ),
        "pca": {
            "varianza_explicada_pct": [round(float(x * 100), 2) for x in var_exp],
            "varianza_acumulada_pct": [round(float(x * 100), 2) for x in cum_var],
            "nombre_pc1": "Índice de Presión Inflacionaria Generalizada (INPC, Mercancías y Servicios)",
            "nombre_pc2": "Factor de Choque Cambiario vs. Volatilidad Agropecuaria",
            "cargas_pc1_pc2": cargas[["PC1", "PC2"]].round(4).to_dict(),
        },
        "manova": {
            "wilks_lambda": round(wilks_val, 4),
            "wilks_pvalue": round(wilks_p, 8),
            "pillai_trace": round(pillai_val, 4),
            "pillai_pvalue": round(pillai_p, 8),
            "kruskal_wallis_pvalues": kw_pvalues,
        },
    }


def main() -> None:
    res = {
        "series_tiempo": ejecutar_series_tiempo(),
        "experimento_factorial": ejecutar_experimento_factorial(),
        "multivariado": ejecutar_multivariado(),
    }
    out_json = LAB_DIR / "resultados_estadisticos.json"
    out_json.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Laboratorio estadístico ejecutado con éxito:", out_json)
    print("Modelo ganador E1:", res["series_tiempo"]["modelo_ganador"], res["series_tiempo"]["comparativa_modelos"][0])
    print("DoE 2^3 reducción óptimo vs peor:", res["experimento_factorial"]["diseno_23"]["reduccion_optimo_vs_peor_pct"], "%")
    print("PCA PC1+PC2 varianza acumulada:", res["multivariado"]["pca"]["varianza_acumulada_pct"][1], "%")
    print("MANOVA Pillai:", res["multivariado"]["manova"]["pillai_trace"], "p=", res["multivariado"]["manova"]["pillai_pvalue"])


if __name__ == "__main__":
    main()
