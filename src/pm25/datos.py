"""Lectura de las series preprocesadas y armado de las variables exógenas.

Las series de data/processed/ ya tienen el preprocesamiento final (notebooks 01 y 05):
top-coding en 1000 µg/m³, horas válidas con >= 75 % de registros e interpolación lineal de
huecos de hasta 3 h por partición. Este módulo las lee igual que el notebook 07.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import ESTACIONES, RUTA_METEO, RUTA_PM25, TZ

COLUMNAS_PM25 = ("hora", "estacion", "pm25", "pm25_modelo")


def _leer(ruta: Path, columnas: tuple[str, ...]) -> pd.DataFrame:
    df = pd.read_csv(ruta)
    faltan = [c for c in columnas if c not in df.columns]
    if faltan:
        raise ValueError(f"Faltan columnas en {Path(ruta).name}: {faltan}")
    df["hora"] = pd.to_datetime(df["hora"], utc=True).dt.tz_convert(TZ)
    if df.duplicated(subset=[c for c in ("estacion", "hora") if c in df.columns]).any():
        raise ValueError(f"Hay horas duplicadas en {Path(ruta).name}")
    return df


def cargar_series(ruta_pm25: Path = RUTA_PM25) -> dict[str, pd.DataFrame]:
    """Una serie horaria por estación, con frecuencia horaria explícita (como `serie()` del 07)."""
    pm = _leer(ruta_pm25, COLUMNAS_PM25)
    return {est: g.set_index("hora").sort_index().asfreq("h")
            for est, g in pm.groupby("estacion") if est in ESTACIONES}


def cargar_meteo(cfg: dict, ruta_meteo: Path = RUTA_METEO) -> pd.DataFrame:
    """Variables meteorológicas de SUMU indexadas por hora (comunes a las dos estaciones)."""
    met = _leer(ruta_meteo, ("hora", *cfg["exog_meteo"]))
    return met.set_index("hora").sort_index()[list(cfg["exog_meteo"])].asfreq("h")


def exogenas(idx: pd.DatetimeIndex, meteo: pd.DataFrame) -> pd.DataFrame:
    """Hora del día + meteorología para las horas `idx` (igual que `exogenas()` del notebook 07)."""
    m = meteo.reindex(idx)
    return pd.concat([pd.DataFrame({"hora": idx.hour}, index=idx), m], axis=1)


def ventana_completa(serie: pd.Series, largo: int) -> pd.Series:
    """True en las horas cuyo tramo de `largo` horas hacia atrás no tiene NaN."""
    return serie.notna().astype(int).rolling(largo).sum().eq(largo)


def meteo_completa_siguientes(idx: pd.DatetimeIndex, meteo: pd.DataFrame, steps: int) -> pd.Series:
    """True en las horas cuyas `steps` horas siguientes tienen toda la meteorología."""
    ok = meteo.reindex(idx).notna().all(axis=1).astype(int)
    # suma de las horas t+1 .. t+steps
    adelante = ok[::-1].rolling(steps).sum()[::-1].shift(-1)
    return adelante.eq(steps) & pd.Series(np.arange(len(idx)) < len(idx) - steps, index=idx)
