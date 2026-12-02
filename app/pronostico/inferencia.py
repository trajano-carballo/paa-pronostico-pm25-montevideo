"""Inferencia del modelo final de PM2,5 para el dashboard.

Capa fina sobre `src/pm25/`, que es la fuente única del pipeline de inferencia. Mantiene la misma
interfaz que el módulo desplegado en el servidor de UTEC (copia exacta en
experiments/servidor/prototipo_desplegado_20261024/inferencia.py), para que vista.py y las 12
pruebas originales sigan sin cambios.

Usa el modelo congelado (entrenado con Curva de Maroñas 2024-2025) sin reentrenarlo. Para un
origen elegido toma las 168 h anteriores de PM2,5 medido y la meteorología de las 24 h siguientes,
y pronostica t+1 a t+24.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd

try:
    import pm25  # noqa: F401
except ImportError:  # al importar el módulo sin app/app.py ni conftest: agregar src/ del repo
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pm25 import config as _config  # noqa: E402
from pm25 import datos as _datos  # noqa: E402
from pm25 import inferencia as _inferencia  # noqa: E402
from pm25 import modelo as _modelo  # noqa: E402
from pm25 import normativa as _normativa  # noqa: E402

TZ = _config.TZ
H = pd.Timedelta(hours=1)
UMBRAL_24H = _normativa.UMBRAL_24H
ESTACIONES = _config.ESTACIONES
INICIO_PRUEBA = pd.Timestamp(_config.CORTE_TEST, tz=TZ)

RAIZ = Path(os.environ.get("PM25_RAIZ", Path(__file__).resolve().parents[2]))
RUTA_MODELO = RAIZ / "models" / "modelo_final.joblib"
RUTA_CONFIG = RAIZ / "configs" / "modelo_final.json"
RUTA_PM25 = RAIZ / "data" / "processed" / "pm25_horario_preprocesado.csv"
RUTA_METEO = RAIZ / "data" / "processed" / "meteorologia_horaria_preprocesada.csv"

COLUMNAS_PM25 = set(_datos.COLUMNAS_PM25)

# Misma clase de error que src/pm25: lo que falle se informa como EntradaInvalida.
EntradaInvalida = _inferencia.EntradaInvalida


def _como_entrada_invalida(e: Exception) -> EntradaInvalida:
    return e if isinstance(e, EntradaInvalida) else EntradaInvalida(str(e))


def cargar_config(ruta: Path = RUTA_CONFIG) -> dict:
    try:
        return _config.cargar_config(Path(ruta))
    except (ValueError, OSError) as e:
        raise _como_entrada_invalida(e) from e


def verificar_versiones(cfg: dict) -> None:
    """sklearn y skforecast deben coincidir con el entrenamiento; xgboost solo avisa si difiere."""
    try:
        _modelo.verificar_versiones(cfg)
    except RuntimeError as e:
        raise _como_entrada_invalida(e) from e


def cargar_modelo(ruta: Path = RUTA_MODELO, cfg: dict | None = None):
    cfg = cfg or cargar_config()
    verificar_versiones(cfg)
    if not Path(ruta).exists():
        raise EntradaInvalida(f"No se encontró el modelo en {ruta}")
    # El control de SHA-256 de src/pm25 se aplica cuando se usa el modelo del repo.
    metadata = _config.RUTA_METADATA if Path(ruta).resolve() == _config.RUTA_MODELO.resolve() else None
    try:
        return _modelo.cargar_modelo(Path(ruta), metadata, cfg=cfg, n_jobs=1)  # servidor compartido: 1 núcleo
    except (ValueError, RuntimeError) as e:
        raise _como_entrada_invalida(e) from e


def cargar_datos(cfg: dict | None = None, ruta_pm25: Path = RUTA_PM25, ruta_meteo: Path = RUTA_METEO):
    """Devuelve {estación: serie horaria de PM2,5} y la meteorología horaria."""
    cfg = cfg or cargar_config()
    try:
        todas = _datos.cargar_series(Path(ruta_pm25))
        meteo = _datos.cargar_meteo(cfg, Path(ruta_meteo))
    except ValueError as e:
        raise _como_entrada_invalida(e) from e
    series = {}
    for est in ESTACIONES:
        if est not in todas or todas[est].empty:
            raise EntradaInvalida(f"No hay datos de {est}")
        series[est] = todas[est][["pm25", "pm25_modelo"]]
    return series, meteo


def origenes_validos(serie: pd.DataFrame, meteo: pd.DataFrame, cfg: dict) -> pd.DatetimeIndex:
    """Orígenes del período de prueba con ventana de 168 h completa y meteorología completa en t+1..t+24."""
    return _inferencia.origenes_validos(serie["pm25_modelo"], meteo, cfg)


def pronosticar(forecaster, cfg: dict, serie: pd.DataFrame, meteo: pd.DataFrame,
                origen: pd.Timestamp) -> pd.DataFrame:
    """Pronóstico de t+1 a t+24 desde `origen`, junto con el valor medido."""
    if origen.tzinfo is None:
        origen = origen.tz_localize(TZ)
    if origen not in origenes_validos(serie, meteo, cfg):
        raise EntradaInvalida("Origen no válido: fuera del período de prueba o sin datos completos "
                              "(168 h de PM2,5 anteriores y meteorología de las 24 h siguientes)")
    ventana, exog = _inferencia.armar_entrada_serie(serie["pm25_modelo"], meteo, origen, cfg)
    p = _inferencia.predecir(forecaster, ventana, exog, cfg)
    salida = pd.DataFrame({"h": p["h"].to_numpy(),
                           "pronostico": p["pm25_pronostico"].to_numpy(dtype=float),
                           "real": serie["pm25"].reindex(p.index).to_numpy()}, index=p.index)
    salida.index.name = "hora"
    return salida


def resumen(salida: pd.DataFrame) -> dict:
    """Promedios de 24 h frente al límite diario, y error del pronóstico donde hay dato real."""
    return _normativa.resumen(salida["pronostico"], salida["real"])
