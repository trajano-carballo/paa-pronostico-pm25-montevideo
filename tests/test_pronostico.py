"""Prueba integral de preprocesamiento a inferencia y formato de la salida (guía 4.5)."""
import numpy as np
import pandas as pd
import pytest

from pm25 import ESTACIONES, origenes_disponibles, pronosticar
from pm25.config import RUTA_PREDICCIONES, TZ


@pytest.fixture(scope="module")
def guardadas():
    p = pd.read_csv(RUTA_PREDICCIONES)
    for c in ("hora", "origen"):
        p[c] = pd.to_datetime(p[c], utc=True).dt.tz_convert(TZ)
    return p


def test_origenes_disponibles_como_en_el_informe(rec):
    # Informe, sección 4.2: 3.289 momentos en Curva de Maroñas y 3.111 en Museo Romántico.
    assert len(origenes_disponibles("Curva de Maroñas", rec)) == 3289
    assert len(origenes_disponibles("Museo Romántico", rec)) == 3111


@pytest.mark.parametrize("estacion", ESTACIONES)
def test_formato_tipo_y_rango_de_la_salida(rec, estacion):
    origen = pd.Timestamp("2026-03-10 08:00", tz=TZ)
    r = pronosticar(estacion, origen, rec)
    assert len(r) == 24
    assert list(r["h"]) == list(range(1, 25))
    assert isinstance(r.index, pd.DatetimeIndex) and str(r.index.tz) == TZ
    assert r.index.equals(pd.date_range(origen + pd.Timedelta(hours=1), periods=24, freq="h"))
    assert r["pm25_pronostico"].dtype == np.float64
    assert np.isfinite(r["pm25_pronostico"]).all()
    assert (r["pm25_pronostico"] >= 0).all()
    assert (r["pm25_pronostico"] < 1000).all()  # tope del top-coding


@pytest.mark.parametrize("estacion", ESTACIONES)
def test_integral_reproduce_la_evaluacion_final(rec, guardadas, estacion):
    """De las series preprocesadas a la predicción: igual a results/predicciones_test_2026.csv.gz."""
    origenes = origenes_disponibles(estacion, rec)
    muestra = np.random.default_rng(42).choice(len(origenes), 20, replace=False)
    g = guardadas[guardadas["estacion"] == estacion].set_index(["origen", "hora"])
    for i in muestra:
        o = origenes[i]
        r = pronosticar(estacion, o, rec)
        ref = g.loc[o]["XGB + meteo (final)"].reindex(r.index)
        np.testing.assert_allclose(r["pm25_pronostico"].to_numpy(), ref.to_numpy(), rtol=0, atol=1e-6)
        real = g.loc[o]["real"].reindex(r.index)
        np.testing.assert_array_equal(r["pm25_real"].isna(), real.isna())


def test_pronostico_es_determinista(rec):
    a = pronosticar("Museo Romántico", "2026-04-02 18:00", rec)
    b = pronosticar("Museo Romántico", "2026-04-02 18:00", rec)
    pd.testing.assert_frame_equal(a, b)
