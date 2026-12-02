"""Rutas, constantes y lectura de la configuración congelada del modelo final."""
from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

RUTA_CONFIG = RAIZ / "configs" / "modelo_final.json"
RUTA_MODELO = RAIZ / "models" / "modelo_final.joblib"
RUTA_METADATA = RAIZ / "models" / "metadata.json"
RUTA_PM25 = RAIZ / "data" / "processed" / "pm25_horario_preprocesado.csv"
RUTA_METEO = RAIZ / "data" / "processed" / "meteorologia_horaria_preprocesada.csv"
RUTA_PREDICCIONES = RAIZ / "results" / "predicciones_test_2026.csv.gz"

TZ = "America/Montevideo"
ESTACIONES = ("Curva de Maroñas", "Museo Romántico")
# Inicio del período de prueba (enero a mayo de 2026), igual que en los notebooks 01, 05 y 07.
CORTE_TEST = "2026-01-01"
SEMILLA = 42


def cargar_config(ruta: Path = RUTA_CONFIG) -> dict:
    """Lee configs/modelo_final.json (la configuración congelada en el notebook 06)."""
    with open(ruta, encoding="utf-8") as f:
        cfg = json.load(f)
    faltan = {"lags", "steps", "exog_calendario", "exog_meteo"} - cfg.keys()
    if faltan:
        raise ValueError(f"Faltan claves en {ruta.name}: {sorted(faltan)}")
    return cfg


def columnas_exogenas(cfg: dict) -> list[str]:
    """Orden de las variables exógenas con el que se entrenó el modelo: hora + meteorología."""
    return list(cfg["exog_calendario"]) + list(cfg["exog_meteo"])
