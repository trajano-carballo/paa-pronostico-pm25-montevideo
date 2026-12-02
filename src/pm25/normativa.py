"""Lectura del pronóstico frente a la normativa (Decreto 135/021), como en el módulo del dashboard."""
from __future__ import annotations

import numpy as np
import pandas as pd

UMBRAL_24H = 25.0          # Decreto 135/021, media de 24 horas (µg/m³)
MIN_HORAS_REALES = 18      # 75 % de 24 h, mismo criterio de completitud que la agregación horaria


def resumen(pronostico: pd.Series, real: pd.Series) -> dict:
    """Promedios de 24 h frente al límite diario, y error del pronóstico donde hay dato real."""
    pron = pronostico.mean()
    con_real = real.notna()
    prom_real = real[con_real].mean() if con_real.sum() >= MIN_HORAS_REALES else np.nan
    err = (pronostico[con_real] - real[con_real]).abs()
    return {"promedio_pronosticado": float(pron),
            "supera_pronosticado": bool(pron > UMBRAL_24H),
            "promedio_real": float(prom_real),
            "supera_real": (bool(prom_real > UMBRAL_24H) if np.isfinite(prom_real) else None),
            "mae": float(err.mean()) if len(err) else np.nan,
            "horas_con_dato_real": int(con_real.sum())}
