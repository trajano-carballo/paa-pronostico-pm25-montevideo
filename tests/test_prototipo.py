"""Pruebas del pipeline de inferencia (guía PAA, sección 4.5).

Ejecutar desde proyecto-bdd:  pytest -q pronostico/tests/test_inferencia.py

Son las 12 pruebas originales del módulo desplegado en el servidor (las que cita el informe).
Adaptación al repo del PAA: solo cambia la ruta de import (app/ en lugar de proyecto-bdd/).
Desde la raíz de este repo:  pytest -q tests/test_prototipo.py
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from pronostico import inferencia as inf  # noqa: E402

warnings.filterwarnings("ignore")


@pytest.fixture(scope="module")
def cfg():
    return inf.cargar_config()


@pytest.fixture(scope="module")
def modelo(cfg):
    return inf.cargar_modelo(cfg=cfg)


@pytest.fixture(scope="module")
def datos(cfg):
    return inf.cargar_datos(cfg)


# 1. Carga del modelo y de los artefactos
def test_modelo_carga_y_coincide_con_config(modelo, cfg):
    assert modelo.is_fitted
    assert modelo.window_size == max(cfg["lags"])
    assert list(modelo.exog_names_in_) == ["hora"] + cfg["exog_meteo"]


def test_modelo_inexistente_falla(cfg, tmp_path):
    with pytest.raises(inf.EntradaInvalida):
        inf.cargar_modelo(tmp_path / "no_existe.joblib", cfg)


# 2. Validación del esquema de entrada
def test_esquema_pm25_invalido(cfg, tmp_path):
    malo = tmp_path / "pm25.csv"
    pd.DataFrame({"hora": ["2026-01-01 00:00:00-03:00"], "estacion": ["Curva de Maroñas"], "pm25": [5.0]}).to_csv(malo, index=False)
    with pytest.raises(inf.EntradaInvalida, match="Faltan columnas"):
        inf.cargar_datos(cfg, ruta_pm25=malo)


def test_esquema_meteo_invalido(cfg, tmp_path):
    malo = tmp_path / "meteo.csv"
    pd.DataFrame({"hora": ["2026-01-01 00:00:00-03:00"], "temperatura": [20.0]}).to_csv(malo, index=False)
    with pytest.raises(inf.EntradaInvalida, match="Faltan columnas"):
        inf.cargar_datos(cfg, ruta_meteo=malo)


def test_series_horarias_regulares(datos):
    series, meteo = datos
    for s in list(series.values()) + [meteo]:
        assert s.index.is_unique and s.index.freqstr == "h"


# 3. Tratamiento de orígenes inválidos
def test_origen_fuera_de_prueba(modelo, cfg, datos):
    series, meteo = datos
    with pytest.raises(inf.EntradaInvalida):
        inf.pronosticar(modelo, cfg, series["Curva de Maroñas"], meteo, pd.Timestamp("2025-06-01 12:00", tz=inf.TZ))


def test_origen_con_ventana_incompleta(modelo, cfg, datos):
    series, meteo = datos
    # Museo Romántico empieza el 01/01/2026: el 03/01 no hay 168 h de historia
    with pytest.raises(inf.EntradaInvalida):
        inf.pronosticar(modelo, cfg, series["Museo Romántico"], meteo, pd.Timestamp("2026-01-03 12:00", tz=inf.TZ))


# 4. Prueba integral del flujo y 5. formato y rango de la salida
@pytest.mark.parametrize("estacion", inf.ESTACIONES)
def test_flujo_completo(modelo, cfg, datos, estacion):
    series, meteo = datos
    validos = inf.origenes_validos(series[estacion], meteo, cfg)
    assert len(validos) > 0
    for origen in (validos[0], validos[len(validos) // 2], validos[-1]):
        salida = inf.pronosticar(modelo, cfg, series[estacion], meteo, origen)
        assert list(salida.columns) == ["h", "pronostico", "real"]
        assert len(salida) == cfg["steps"]
        assert salida.index[0] == origen + inf.H
        assert (salida.index.to_series().diff().dropna() == inf.H).all()
        assert salida["h"].tolist() == list(range(1, cfg["steps"] + 1))
        assert np.isfinite(salida["pronostico"]).all()
        assert salida["pronostico"].between(-10, 1000).all()   # escala de la serie con top-coding
        r = inf.resumen(salida)
        assert set(r) >= {"promedio_pronosticado", "supera_pronosticado", "promedio_real", "mae"}
        assert r["supera_pronosticado"] == (r["promedio_pronosticado"] > inf.UMBRAL_24H)


def test_reproducible(modelo, cfg, datos):
    series, meteo = datos
    origen = inf.origenes_validos(series["Curva de Maroñas"], meteo, cfg)[100]
    a = inf.pronosticar(modelo, cfg, series["Curva de Maroñas"], meteo, origen)
    b = inf.pronosticar(modelo, cfg, series["Curva de Maroñas"], meteo, origen)
    pd.testing.assert_frame_equal(a, b)


def test_sklearn_distinto_falla(cfg):
    malo = {**cfg, "versiones": {**cfg.get("versiones", {}), "sklearn": "0.0.0"}}
    with pytest.raises(inf.EntradaInvalida, match="Versiones distintas"):
        inf.verificar_versiones(malo)


def test_xgboost_distinto_solo_avisa(cfg):
    distinto = {**cfg, "versiones": {**cfg.get("versiones", {}), "xgboost": "0.0.0"}}
    with pytest.warns(UserWarning, match="xgboost"):
        inf.verificar_versiones(distinto)
