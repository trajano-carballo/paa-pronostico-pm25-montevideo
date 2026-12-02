"""Inferencia del modelo final de PM2,5 para el dashboard.

Usa el modelo congelado (entrenado con Curva de Maroñas 2024-2025) sin reentrenarlo.
El dashboard reproduce el período de prueba (enero a mayo de 2026): para un origen
elegido toma las 168 h anteriores de PM2,5 medido y la meteorología de las 24 h
siguientes, y pronostica t+1 a t+24.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

TZ = "America/Montevideo"
H = pd.Timedelta(hours=1)
UMBRAL_24H = 25.0                       # Decreto 135/021, media de 24 horas (µg/m³)
ESTACIONES = ("Curva de Maroñas", "Museo Romántico")
INICIO_PRUEBA = pd.Timestamp("2026-01-01", tz=TZ)

# Adaptación al repo del PAA: los artefactos se leen de la raíz del repo (models/, configs/,
# data/processed/). En el servidor estaban copiados en pronostico/artefactos/.
RAIZ = Path(os.environ.get("PM25_RAIZ", Path(__file__).resolve().parents[2]))
RUTA_MODELO = RAIZ / "models" / "modelo_final.joblib"
RUTA_CONFIG = RAIZ / "configs" / "modelo_final.json"
RUTA_PM25 = RAIZ / "data" / "processed" / "pm25_horario_preprocesado.csv"
RUTA_METEO = RAIZ / "data" / "processed" / "meteorologia_horaria_preprocesada.csv"

COLUMNAS_PM25 = {"hora", "estacion", "pm25", "pm25_modelo"}


class EntradaInvalida(ValueError):
    """Datos, modelo u origen que no cumplen lo que espera el pipeline."""


def cargar_config(ruta: Path = RUTA_CONFIG) -> dict:
    cfg = json.loads(Path(ruta).read_text(encoding="utf-8"))
    for clave in ("lags", "steps", "exog_meteo"):
        if clave not in cfg:
            raise EntradaInvalida(f"Falta '{clave}' en {ruta}")
    return cfg


def verificar_versiones(cfg: dict) -> None:
    """sklearn y skforecast deben coincidir con el entrenamiento; xgboost solo avisa si difiere."""
    import warnings
    import sklearn
    import skforecast
    import xgboost
    instaladas = {"skforecast": skforecast.__version__, "sklearn": sklearn.__version__, "xgboost": xgboost.__version__}
    distintas = {k: (v, instaladas[k]) for k, v in cfg.get("versiones", {}).items() if instaladas.get(k) != v}
    estrictas = {k: d for k, d in distintas.items() if k != "xgboost"}
    if estrictas:
        detalle = ", ".join(f"{k} {esp} (instalada {inst})" for k, (esp, inst) in estrictas.items())
        raise EntradaInvalida(f"Versiones distintas a las del entrenamiento: {detalle}")
    if "xgboost" in distintas:
        esp, inst = distintas["xgboost"]
        warnings.warn(f"xgboost {inst} instalada; el modelo se entrenó con {esp}. "
                      "Verificado contra los pronósticos del notebook 07.")


def cargar_modelo(ruta: Path = RUTA_MODELO, cfg: dict | None = None):
    cfg = cfg or cargar_config()
    verificar_versiones(cfg)
    if not Path(ruta).exists():
        raise EntradaInvalida(f"No se encontró el modelo en {ruta}")
    try:
        f = joblib.load(ruta)
    except Exception as e:
        # Adaptación al repo del PAA: el modelo se guardó en Linux; en Windows se carga con la
        # compatibilidad de src/pm25/modelo.py (no cambia las predicciones).
        if "corrupted" not in str(e):
            raise
        from pm25.modelo import cargar_joblib
        f = cargar_joblib(ruta)
    if not hasattr(f, "predict") or not getattr(f, "is_fitted", False):
        raise EntradaInvalida("El archivo no contiene un modelo entrenado")
    esperadas = ["hora"] + cfg["exog_meteo"]
    if list(f.exog_names_in_) != esperadas or f.window_size != max(cfg["lags"]):
        raise EntradaInvalida("El modelo no coincide con la configuración congelada")
    f.estimator.set_params(n_jobs=1)    # servidor compartido: un solo núcleo para predecir
    return f


def _leer_horario(ruta: Path, columnas: set[str]) -> pd.DataFrame:
    df = pd.read_csv(ruta)
    faltan = columnas - set(df.columns)
    if faltan:
        raise EntradaInvalida(f"Faltan columnas en {Path(ruta).name}: {sorted(faltan)}")
    df["hora"] = pd.to_datetime(df["hora"], utc=True).dt.tz_convert(TZ)
    if df.duplicated(subset=[c for c in ("estacion", "hora") if c in df.columns]).any():
        raise EntradaInvalida(f"Hay horas duplicadas en {Path(ruta).name}")
    return df


def cargar_datos(cfg: dict | None = None, ruta_pm25: Path = RUTA_PM25, ruta_meteo: Path = RUTA_METEO):
    """Devuelve {estación: serie horaria de PM2,5} y la meteorología horaria."""
    cfg = cfg or cargar_config()
    pm = _leer_horario(ruta_pm25, COLUMNAS_PM25)
    met = _leer_horario(ruta_meteo, {"hora", *cfg["exog_meteo"]})
    series = {}
    for est in ESTACIONES:
        s = pm[pm["estacion"] == est].set_index("hora").sort_index()[["pm25", "pm25_modelo"]]
        if s.empty:
            raise EntradaInvalida(f"No hay datos de {est}")
        series[est] = s.asfreq("h")
    meteo = met.set_index("hora").sort_index()[cfg["exog_meteo"]].asfreq("h")
    return series, meteo


def origenes_validos(serie: pd.DataFrame, meteo: pd.DataFrame, cfg: dict) -> pd.DatetimeIndex:
    """Orígenes del período de prueba con ventana de 168 h completa y meteorología completa en t+1..t+24."""
    L, steps = max(cfg["lags"]), cfg["steps"]
    ventana_ok = serie["pm25_modelo"].notna().astype(int).rolling(L).sum().eq(L)
    met_ok = meteo.reindex(serie.index).notna().all(axis=1).astype(int)
    futuro_ok = met_ok.rolling(steps).sum().shift(-steps).eq(steps)
    ok = ventana_ok & futuro_ok & (serie.index >= INICIO_PRUEBA)
    return serie.index[ok.to_numpy()]


def pronosticar(forecaster, cfg: dict, serie: pd.DataFrame, meteo: pd.DataFrame,
                origen: pd.Timestamp) -> pd.DataFrame:
    """Pronóstico de t+1 a t+24 desde `origen`, junto con el valor medido."""
    L, steps = max(cfg["lags"]), cfg["steps"]
    if origen.tzinfo is None:
        origen = origen.tz_localize(TZ)
    if origen not in origenes_validos(serie, meteo, cfg):
        raise EntradaInvalida("Origen no válido: fuera del período de prueba o sin datos completos "
                              "(168 h de PM2,5 anteriores y meteorología de las 24 h siguientes)")
    ventana = serie["pm25_modelo"].loc[origen - (L - 1) * H: origen]
    horas = pd.date_range(origen + H, periods=steps, freq="h")
    exog = pd.concat([pd.DataFrame({"hora": horas.hour}, index=horas),
                      meteo.reindex(horas)[cfg["exog_meteo"]]], axis=1)
    pred = forecaster.predict(steps=steps, last_window=ventana, exog=exog)
    salida = pd.DataFrame({"h": np.arange(1, steps + 1),
                           "pronostico": pred.to_numpy(dtype=float),
                           "real": serie["pm25"].reindex(horas).to_numpy()}, index=horas)
    salida.index.name = "hora"
    if not np.isfinite(salida["pronostico"]).all():
        raise EntradaInvalida("El modelo devolvió valores no numéricos")
    return salida


def resumen(salida: pd.DataFrame) -> dict:
    """Promedios de 24 h frente al límite diario, y error del pronóstico donde hay dato real."""
    pron = salida["pronostico"].mean()
    con_real = salida["real"].notna()
    real = salida.loc[con_real, "real"].mean() if con_real.sum() >= 18 else np.nan   # 75 % de 24 h
    err = (salida.loc[con_real, "pronostico"] - salida.loc[con_real, "real"]).abs()
    return {"promedio_pronosticado": float(pron),
            "supera_pronosticado": bool(pron > UMBRAL_24H),
            "promedio_real": float(real),
            "supera_real": (bool(real > UMBRAL_24H) if np.isfinite(real) else None),
            "mae": float(err.mean()) if len(err) else np.nan,
            "horas_con_dato_real": int(con_real.sum())}
