"""Pipeline de inferencia del pronóstico horario de PM2.5 (t+1 a t+24), sin reentrenar.

Uso mínimo:

    from pm25 import Recursos, pronosticar
    rec = Recursos.cargar()                      # configuración, modelo y series
    pronosticar("Museo Romántico", "2026-03-10 08:00", rec)
"""
from .config import ESTACIONES, cargar_config
from .inferencia import (EntradaInvalida, Recursos, armar_entrada, origenes_disponibles, predecir,
                         pronosticar, rango_origenes)
from .modelo import cargar_modelo

__all__ = ["ESTACIONES", "EntradaInvalida", "Recursos", "armar_entrada", "cargar_config", "cargar_modelo",
           "origenes_disponibles", "predecir", "pronosticar", "rango_origenes"]
