"""Pipeline de inferencia: validar la entrada, armar la ventana y pronosticar t+1 a t+24.

La lógica es la del notebook 07 (sección 5): con el modelo ya ajustado, desde un origen `o`
se usan como rezagos las 168 horas de `pm25_modelo` que terminan en `o` y como exógenas la
hora del día y la meteorología de las 24 horas siguientes, y se llama a
`forecaster.predict(steps=24, last_window=..., exog=...)`. No se reentrena nada.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import datos
from .config import CORTE_TEST, ESTACIONES, TZ, cargar_config, columnas_exogenas

H = pd.Timedelta(hours=1)


class EntradaInvalida(ValueError):
    """La entrada no cumple el esquema o no alcanza para pronosticar."""


def _largo_ventana(cfg: dict) -> int:
    return max(cfg["lags"])


def _a_timestamp(origen) -> pd.Timestamp:
    try:
        o = pd.Timestamp(origen)
    except (TypeError, ValueError) as e:
        raise EntradaInvalida(f"Fecha de origen no válida: {origen!r}") from e
    if o is pd.NaT:
        raise EntradaInvalida("La fecha de origen es NaT")
    o = o.tz_localize(TZ) if o.tzinfo is None else o.tz_convert(TZ)
    if o != o.floor("h"):
        raise EntradaInvalida(f"El origen tiene que ser una hora en punto: {o}")
    return o


# --- Validación del esquema -----------------------------------------------------------------

def validar_ventana(ventana: pd.Series, origen: pd.Timestamp, cfg: dict) -> None:
    """Ventana de PM2.5: 168 valores horarios consecutivos, sin NaN, que terminan en el origen."""
    largo = _largo_ventana(cfg)
    if not isinstance(ventana, pd.Series):
        raise EntradaInvalida("La ventana de PM2.5 tiene que ser una pandas.Series")
    if not isinstance(ventana.index, pd.DatetimeIndex) or ventana.index.tz is None:
        raise EntradaInvalida("La ventana necesita un índice de fechas con zona horaria")
    if len(ventana) != largo:
        raise EntradaInvalida(f"La ventana tiene {len(ventana)} horas y se necesitan {largo}")
    esperado = pd.date_range(end=origen, periods=largo, freq="h")
    if not ventana.index.equals(esperado):
        raise EntradaInvalida("La ventana no es horaria y consecutiva o no termina en el origen")
    if ventana.isna().any():
        raise EntradaInvalida(f"La ventana de {largo} h tiene {int(ventana.isna().sum())} horas sin dato")
    if not np.isfinite(ventana.to_numpy(dtype=float)).all():
        raise EntradaInvalida("La ventana tiene valores no finitos")
    if (ventana < 0).any():
        raise EntradaInvalida("La ventana tiene concentraciones negativas")


def validar_exogenas(exog: pd.DataFrame, origen: pd.Timestamp, cfg: dict) -> None:
    """Exógenas: columnas hora + 6 meteorológicas, 24 horas siguientes al origen, sin NaN."""
    steps, cols = cfg["steps"], columnas_exogenas(cfg)
    if not isinstance(exog, pd.DataFrame):
        raise EntradaInvalida("Las exógenas tienen que ser un pandas.DataFrame")
    faltan = [c for c in cols if c not in exog.columns]
    if faltan:
        raise EntradaInvalida(f"Faltan columnas exógenas: {faltan}")
    esperado = pd.date_range(start=origen + H, periods=steps, freq="h")
    if not isinstance(exog.index, pd.DatetimeIndex) or not exog.index.equals(esperado):
        raise EntradaInvalida(f"Las exógenas tienen que cubrir las {steps} horas siguientes al origen")
    if exog[cols].isna().any().any():
        n = int(exog[cols].isna().any(axis=1).sum())
        raise EntradaInvalida(f"Faltan datos meteorológicos en {n} de las {steps} horas a pronosticar")
    if not exog["hora"].eq(exog.index.hour).all():
        raise EntradaInvalida("La columna 'hora' no coincide con la hora del índice")


# --- Armado de la entrada desde las series preprocesadas ------------------------------------

@dataclass
class Recursos:
    """Todo lo que necesita el pipeline: configuración, modelo y series preprocesadas."""
    cfg: dict
    modelo: object
    series: dict
    meteo: pd.DataFrame

    @classmethod
    def cargar(cls, modelo=None) -> "Recursos":
        from .modelo import cargar_modelo
        cfg = cargar_config()
        return cls(cfg=cfg, modelo=modelo if modelo is not None else cargar_modelo(),
                   series=datos.cargar_series(), meteo=datos.cargar_meteo(cfg))


def rango_origenes(estacion: str, rec: Recursos) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Primer y último origen posibles en el período de prueba (enero a mayo de 2026).

    Igual que en el notebook 07: el primer origen es la última hora de 2025 (pronostica desde
    el 1/1/2026 00:00) y el último deja 24 horas medidas por delante.
    """
    if estacion not in rec.series:
        raise EntradaInvalida(f"Estación desconocida: {estacion!r}. Opciones: {list(ESTACIONES)}")
    return rango_serie(rec.series[estacion].index, rec.cfg)


def rango_serie(idx: pd.DatetimeIndex, cfg: dict) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Primer y último origen posibles para una serie con índice horario `idx`."""
    primero = max(pd.Timestamp(CORTE_TEST, tz=TZ) - H, idx[0] + (_largo_ventana(cfg) - 1) * H)
    return primero, idx[-1] - cfg["steps"] * H


def armar_entrada_serie(serie_modelo: pd.Series, meteo: pd.DataFrame, origen, cfg: dict,
                        nombre: str = "la serie") -> tuple[pd.Series, pd.DataFrame]:
    """(ventana de 168 h, exógenas de las 24 h siguientes), validadas, a partir de una serie de pm25_modelo."""
    o = _a_timestamp(origen)
    primero, ultimo = rango_serie(serie_modelo.index, cfg)
    if not primero <= o <= ultimo:
        raise EntradaInvalida(f"Origen fuera de rango para {nombre}: {o} (válido de {primero} a {ultimo})")
    largo, steps = _largo_ventana(cfg), cfg["steps"]
    ventana = serie_modelo.loc[o - (largo - 1) * H: o]
    idx_fut = pd.date_range(start=o + H, periods=steps, freq="h")
    exog = datos.exogenas(idx_fut, meteo)
    validar_ventana(ventana, o, cfg)
    validar_exogenas(exog, o, cfg)
    return ventana, exog


def armar_entrada(estacion: str, origen, rec: Recursos) -> tuple[pd.Series, pd.DataFrame]:
    """Devuelve (ventana de 168 h de pm25_modelo, exógenas de las 24 h siguientes), validadas."""
    rango_origenes(estacion, rec)  # valida la estación
    return armar_entrada_serie(rec.series[estacion]["pm25_modelo"], rec.meteo, origen, rec.cfg, estacion)


def origenes_validos(serie_modelo: pd.Series, meteo: pd.DataFrame, cfg: dict) -> pd.DatetimeIndex:
    """Orígenes del período de prueba con la ventana de 168 h y la meteorología de 24 h completas."""
    primero, ultimo = rango_serie(serie_modelo.index, cfg)
    ok = (datos.ventana_completa(serie_modelo, _largo_ventana(cfg))
          & datos.meteo_completa_siguientes(serie_modelo.index, meteo, cfg["steps"]))
    ok = ok[(ok.index >= primero) & (ok.index <= ultimo)]
    return ok.index[ok.to_numpy()]


def origenes_disponibles(estacion: str, rec: Recursos) -> pd.DatetimeIndex:
    """Orígenes del período de prueba con la ventana de 168 h y la meteorología de 24 h completas."""
    rango_origenes(estacion, rec)  # valida la estación
    return origenes_validos(rec.series[estacion]["pm25_modelo"], rec.meteo, rec.cfg)


# --- Pronóstico -----------------------------------------------------------------------------

def predecir(modelo, ventana: pd.Series, exog: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Pronóstico t+1..t+24 a partir de una ventana y exógenas ya validadas."""
    origen = ventana.index[-1]
    validar_ventana(ventana, origen, cfg)
    validar_exogenas(exog, origen, cfg)
    p = modelo.predict(steps=cfg["steps"], last_window=ventana, exog=exog[columnas_exogenas(cfg)])
    salida = pd.DataFrame({"h": np.arange(1, cfg["steps"] + 1), "pm25_pronostico": p.to_numpy(dtype=float)},
                          index=pd.DatetimeIndex(p.index, name="hora"))
    if len(salida) != cfg["steps"] or not np.isfinite(salida["pm25_pronostico"]).all():
        raise RuntimeError("El modelo devolvió un pronóstico incompleto o con valores no finitos")
    return salida


def pronosticar(estacion: str, origen, rec: Recursos | None = None) -> pd.DataFrame:
    """Punto de entrada del prototipo: estación + fecha/hora de origen -> 24 valores horarios.

    Devuelve un DataFrame indexado por hora (America/Montevideo) con las columnas
    `h` (1..24), `pm25_pronostico` y `pm25_real` (lo que se midió, NaN si no hay dato válido).
    """
    rec = rec or Recursos.cargar()
    ventana, exog = armar_entrada(estacion, origen, rec)
    salida = predecir(rec.modelo, ventana, exog, rec.cfg)
    salida["pm25_real"] = rec.series[estacion]["pm25"].reindex(salida.index).to_numpy()
    return salida
