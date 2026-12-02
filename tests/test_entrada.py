"""Esquema de entrada y entradas inválidas (guía 4.5)."""
import numpy as np
import pandas as pd
import pytest

from pm25 import EntradaInvalida, armar_entrada, predecir, pronosticar, rango_origenes
from pm25.datos import cargar_series

ORIGEN = "2026-02-15 12:00"


@pytest.fixture
def entrada(rec):
    return armar_entrada("Curva de Maroñas", ORIGEN, rec)


def test_entrada_valida_tiene_el_esquema_esperado(entrada, rec):
    ventana, exog = entrada
    o = pd.Timestamp(ORIGEN, tz="America/Montevideo")
    assert len(ventana) == 168 and ventana.index[-1] == o and ventana.notna().all()
    assert list(exog.columns) == ["hora", *rec.cfg["exog_meteo"]]
    assert len(exog) == 24 and exog.index[0] == o + pd.Timedelta(hours=1)


def test_estacion_desconocida(rec):
    with pytest.raises(EntradaInvalida, match="Estación desconocida"):
        pronosticar("Tres Cruces", ORIGEN, rec)


@pytest.mark.parametrize("origen", ["2025-06-01 10:00",   # período de desarrollo, no de prueba
                                    "2026-05-25 10:00",   # no quedan 24 h medidas por delante
                                    "2027-01-01 00:00"])
def test_fecha_fuera_de_rango(rec, origen):
    with pytest.raises(EntradaInvalida, match="fuera de rango"):
        pronosticar("Curva de Maroñas", origen, rec)


def test_museo_necesita_168_h_de_historia(rec):
    primero, _ = rango_origenes("Museo Romántico", rec)
    assert primero == pd.Timestamp("2026-01-07 23:00", tz="America/Montevideo")
    with pytest.raises(EntradaInvalida, match="fuera de rango"):
        pronosticar("Museo Romántico", "2026-01-03 12:00", rec)


@pytest.mark.parametrize("origen", ["no es una fecha", "2026-02-15 12:30"])
def test_fecha_mal_formada(rec, origen):
    with pytest.raises(EntradaInvalida):
        pronosticar("Curva de Maroñas", origen, rec)


def test_fecha_sin_zona_horaria_se_toma_como_montevideo(rec):
    a = pronosticar("Curva de Maroñas", pd.Timestamp(ORIGEN), rec)
    b = pronosticar("Curva de Maroñas", pd.Timestamp(ORIGEN, tz="America/Montevideo"), rec)
    pd.testing.assert_frame_equal(a, b)


def test_nan_en_la_ventana(entrada, rec):
    ventana, exog = entrada
    v = ventana.copy()
    v.iloc[10] = np.nan
    with pytest.raises(EntradaInvalida, match="sin dato"):
        predecir(rec.modelo, v, exog, rec.cfg)


def test_origen_real_con_hueco_en_la_ventana_se_rechaza(rec):
    # Museo Romántico tiene 11 horas sin dato en el período de prueba (notebook 01, sección 8):
    # un origen cuya ventana de 168 h incluye una de ellas no está disponible.
    s = rec.series["Museo Romántico"]["pm25_modelo"]
    primero, ultimo = rango_origenes("Museo Romántico", rec)
    hueco = s[s.isna() & (s.index > primero)].index[0]
    with pytest.raises(EntradaInvalida, match="sin dato"):
        pronosticar("Museo Romántico", hueco + pd.Timedelta(hours=2), rec)


def test_ventana_corta(entrada, rec):
    ventana, exog = entrada
    with pytest.raises(EntradaInvalida, match="168"):
        predecir(rec.modelo, ventana.iloc[1:], exog, rec.cfg)


def test_ventana_no_consecutiva(entrada, rec):
    ventana, exog = entrada
    # se saca la hora 100 y se agrega una antes del comienzo: 168 valores, pero con un salto
    idx = ventana.index.delete(100).insert(0, ventana.index[0] - pd.Timedelta(hours=1))
    v = pd.Series(ventana.to_numpy(), index=idx)
    with pytest.raises(EntradaInvalida, match="consecutiva"):
        predecir(rec.modelo, v, exog, rec.cfg)


def test_ventana_sin_zona_horaria(entrada, rec):
    ventana, exog = entrada
    with pytest.raises(EntradaInvalida, match="zona horaria"):
        predecir(rec.modelo, ventana.tz_localize(None), exog, rec.cfg)


@pytest.mark.parametrize("col", ["hora", "temperatura", "viento_u", "visibilidad_km"])
def test_columna_exogena_faltante(entrada, rec, col):
    ventana, exog = entrada
    with pytest.raises(EntradaInvalida, match="Faltan columnas"):
        predecir(rec.modelo, ventana, exog.drop(columns=col), rec.cfg)


def test_nan_en_exogenas(entrada, rec):
    ventana, exog = entrada
    e = exog.copy()
    e.iloc[3, 2] = np.nan
    with pytest.raises(EntradaInvalida, match="meteorológicos"):
        predecir(rec.modelo, ventana, e, rec.cfg)


def test_exogenas_con_horizonte_incompleto(entrada, rec):
    ventana, exog = entrada
    with pytest.raises(EntradaInvalida, match="24 horas"):
        predecir(rec.modelo, ventana, exog.iloc[:23], rec.cfg)


def test_hora_del_dia_inconsistente(entrada, rec):
    ventana, exog = entrada
    e = exog.copy()
    e["hora"] = (e["hora"] + 1) % 24
    with pytest.raises(EntradaInvalida, match="'hora'"):
        predecir(rec.modelo, ventana, e, rec.cfg)


def test_csv_sin_columnas_obligatorias(tmp_path):
    ruta = tmp_path / "pm25.csv"
    pd.DataFrame({"hora": ["2026-01-01 00:00:00-03:00"], "estacion": ["Curva de Maroñas"], "pm25": [1.0]}).to_csv(ruta, index=False)
    with pytest.raises(ValueError, match="pm25_modelo"):
        cargar_series(ruta)
