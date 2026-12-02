"""Sección del dashboard: pronóstico de PM2,5 a 24 horas (Proyecto de Aprendizaje Automático)."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from pronostico import inferencia as inf

GUIA_OMS_24H = 15.0       # OMS (2021), media de 24 horas (µg/m³)
TOLERANCIA_24H = 38.0     # Decreto 135/021: tolerancia de la media de 24 h, hasta 30 días al año


@st.cache_resource
def _modelo():
    cfg = inf.cargar_config()
    return cfg, inf.cargar_modelo(cfg=cfg)


@st.cache_data
def _datos():
    cfg = inf.cargar_config()
    series, meteo = inf.cargar_datos(cfg)
    origenes = {est: inf.origenes_validos(series[est], meteo, cfg) for est in inf.ESTACIONES}
    return series, meteo, origenes


def _local(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return idx.tz_convert(inf.TZ).tz_localize(None)


def _nivel(promedio: float) -> tuple[str, str]:
    """Ubica un promedio de 24 horas respecto del Decreto 135/021 y de la guía de la OMS."""
    if promedio <= GUIA_OMS_24H:
        return "success", ("Cumple el objetivo de 25 µg/m³ del Decreto 135/021 y también la guía de la OMS "
                           "(15 µg/m³).")
    if promedio <= inf.UMBRAL_24H:
        return "info", ("Cumple el objetivo de 25 µg/m³ del Decreto 135/021, pero supera la guía de la OMS "
                        "(15 µg/m³), más exigente.")
    if promedio <= TOLERANCIA_24H:
        return "warning", ("**Supera el objetivo de 25 µg/m³ del Decreto 135/021.** El decreto admite valores de hasta "
                           "38 µg/m³ durante un máximo de 30 días al año; por encima de esa cantidad de días, "
                           "o de 38 µg/m³, no se cumple el objetivo.")
    return "error", ("**Supera el objetivo de 25 µg/m³ del Decreto 135/021 y también su margen de tolerancia "
                     "de 38 µg/m³.**")


def mostrar_pronostico() -> None:
    st.header("Pronóstico de PM2,5 para las próximas 24 horas")
    st.markdown(
        "¿Qué concentración de PM2,5 se espera en las próximas 24 horas, y cómo se ubica su promedio "
        "respecto del objetivo nacional de **25 µg/m³** (Decreto 135/021)?"
    )
    st.info(
        "**Simulación con datos reales.** Las mediciones de PM2,5 de la Intendencia no se publican en tiempo "
        "real ni a diario: antes de publicarse pasan por una validación automática y luego por una revisión "
        "manual. Por eso esta sección no pronostica en tiempo real, sino que reproduce el período enero–mayo de 2026: elegís una estación y un momento, y el modelo pronostica las 24 horas "
        "siguientes usando solo lo que se habría conocido en ese momento. Como ese período ya pasó, "
        "también se muestra lo que realmente se midió."
    )

    try:
        cfg, modelo = _modelo()
        series, meteo, origenes = _datos()
    except Exception as e:
        st.error(f"No se pudo cargar el modelo o los datos: {e}")
        return

    c1, c2, c3 = st.columns(3)
    estacion = c1.selectbox("Estación", inf.ESTACIONES, key="pron_estacion")
    validos = origenes[estacion]
    fechas = sorted(set(validos.date))
    fecha = c2.date_input("Fecha del pronóstico", value=fechas[-1], min_value=fechas[0],
                          max_value=fechas[-1], format="DD/MM/YYYY", key="pron_fecha")
    horas = [o for o in validos if o.date() == fecha]
    if not horas:
        st.warning("Para esa fecha no hay datos completos en esta estación. Elegí otra fecha.")
        return
    origen = c3.selectbox("Hora del pronóstico", horas, index=len(horas) - 1,
                          format_func=lambda o: f"{o:%H:%M}", key="pron_hora")

    try:
        salida = inf.pronosticar(modelo, cfg, series[estacion], meteo, origen)
    except inf.EntradaInvalida as e:
        st.error(str(e))
        return
    r = inf.resumen(salida)

    st.subheader(f"{estacion} · pronóstico emitido el {origen:%d/%m/%Y} a las {origen:%H:%M}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Promedio pronosticado (24 h)", f"{r['promedio_pronosticado']:.1f} µg/m³")
    m2.metric("Objetivo del Decreto 135/021 (24 h)", f"{inf.UMBRAL_24H:.0f} µg/m³")
    m3.metric("Promedio medido (24 h)",
              "sin datos suficientes" if pd.isna(r["promedio_real"]) else f"{r['promedio_real']:.1f} µg/m³")
    m4.metric("Error medio del pronóstico", "—" if pd.isna(r["mae"]) else f"{r['mae']:.1f} µg/m³")

    tipo, texto = _nivel(r["promedio_pronosticado"])
    getattr(st, tipo)(f"**Pronóstico:** {texto}")
    if not pd.isna(r["promedio_real"]):
        _, texto_real = _nivel(r["promedio_real"])
        st.caption(f"Lo que realmente se midió: {texto_real.replace('**', '')}")

    historia = series[estacion]["pm25"].loc[origen - 47 * inf.H: origen]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=_local(historia.index), y=historia, mode="lines+markers",
                             name="Medido (antes del pronóstico)", line={"color": "#94a3b8"}, marker={"size": 4}))
    fig.add_trace(go.Scatter(x=_local(salida.index), y=salida["real"], mode="lines+markers",
                             name="Medido (lo que ocurrió)", line={"color": "#111827"}, marker={"size": 4}))
    fig.add_trace(go.Scatter(x=_local(salida.index), y=salida["pronostico"], mode="lines+markers",
                             name="Pronóstico del modelo", line={"color": "#0284c7", "width": 3}, marker={"size": 5}))
    fig.add_hline(y=inf.UMBRAL_24H, line_dash="dash", line_color="#dc2626",
                  annotation_text="25 µg/m³ (Decreto 135/021, promedio de 24 h)", annotation_position="top left")
    fig.add_vline(x=_local(pd.DatetimeIndex([origen]))[0], line_dash="dot", line_color="#64748b")
    fig.update_layout(xaxis_title="Fecha y hora", yaxis_title="PM2,5 (µg/m³)", hovermode="x unified",
                      legend={"orientation": "h", "y": 1.12}, xaxis={"tickformat": "%d/%m %H:%M"})
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "La línea azul es el pronóstico de las 24 horas siguientes; la negra, lo que realmente se midió, y la gris, "
        "las horas anteriores que el modelo usó como punto de partida. La línea roja marca 25 µg/m³, el objetivo del "
        "Decreto 135/021 para el **promedio** de 24 horas: que una hora suelta lo supere no es, por sí solo, un incumplimiento. "
        "La línea punteada vertical indica el momento del pronóstico."
    )

    with st.expander("Ver los valores hora por hora"):
        tabla = salida.copy()
        tabla.index = tabla.index.strftime("%d/%m %H:%M")
        st.dataframe(tabla.rename(columns={"h": "Horas de anticipación", "pronostico": "Pronóstico (µg/m³)",
                                           "real": "Medido (µg/m³)"}).round(1), use_container_width=True)

    with st.expander("Qué establece la normativa"):
        st.markdown(
            "El **Decreto 135/021**, vigente para PM2,5 desde el 1 de enero de 2024, fija dos objetivos de "
            "calidad del aire:\n\n"
            "| Período | Objetivo del Decreto 135/021 | Tolerancia del decreto | Guía de la OMS (2021) |\n"
            "|---|---|---|---|\n"
            "| Promedio de 24 horas | 25 µg/m³ | hasta 38 µg/m³, como máximo 30 días al año | 15 µg/m³ |\n"
            "| Promedio anual | 15 µg/m³ | — | 5 µg/m³ |\n\n"
            "- Los objetivos se refieren a **promedios**, no a valores de una hora. Una hora por encima de "
            "25 µg/m³ no implica un incumplimiento si el promedio del día queda por debajo.\n"
            "- Esta sección compara con 25 µg/m³ el promedio de las **24 horas siguientes al momento del "
            "pronóstico**. La norma usa el promedio de cada día de calendario, por lo que se trata de una "
            "aproximación para anticipar días con superación.\n"
            "- El objetivo anual no puede evaluarse con un pronóstico de 24 horas.\n"
            "- La guía de la OMS se muestra como referencia sanitaria; no es la norma vigente en Uruguay. La OMS "
            "propone además metas intermedias para avanzar de forma gradual hacia su guía, y los valores del "
            "decreto coinciden con ellas: 25 µg/m³ de 24 horas con la meta intermedia 4 y 15 µg/m³ anual con la "
            "meta intermedia 3."
        )

    with st.expander("Qué tan confiable es el pronóstico"):
        st.markdown(
            "Resultados en enero–mayo de 2026, un período que el modelo no vio durante su entrenamiento:\n\n"
            "- **Las primeras horas son las más confiables.** El pronóstico de la hora siguiente se equivocó en "
            "promedio 4,3 µg/m³ en Curva de Maroñas y 2,7 µg/m³ en Museo Romántico. Considerando las 24 horas, "
            "el error medio fue de 6,8 y 5,7 µg/m³: crece sobre todo en las primeras 6 horas y después mucho más lento.\n"
            "- **Se queda corto cuando la concentración es alta.** En las horas en que el valor real estuvo entre "
            "25 y 50 µg/m³ (en promedio, unos 35), el modelo pronosticó en promedio unos 20 µg/m³; por encima de "
            "100 µg/m³, entre 30 y 46. Con una hora de anticipación la diferencia es menor (unos 28 µg/m³ para el "
            "mismo rango de 25 a 50), pero sigue quedando por debajo.\n"
            "- **Cuando anuncia una superación, suele acertar, pero no detecta la mayoría.** Del total de veces "
            "en que el promedio de las 24 horas siguientes superó 25 µg/m³, el modelo lo anticipó en el 16 % "
            "(Curva de Maroñas) y el 11 % (Museo Romántico) de los casos.\n\n"
            "Por eso el pronóstico es **orientativo**: sirve para conocer el nivel esperado, pero no debe usarse "
            "como único sistema de alerta."
        )

    with st.expander("Cómo funciona y limitaciones"):
        st.markdown(
            "- El modelo es un **XGBoost** entrenado una sola vez con datos de Curva de Maroñas de 2024 y 2025; "
            "no se vuelve a entrenar. Usa las últimas 168 horas de PM2,5 de la estación, la hora del día y "
            "seis variables meteorológicas del Aeropuerto de Carrasco (SUMU).\n"
            "- En esta simulación, la meteorología de las 24 horas siguientes es la **medida** en SUMU, no un "
            "pronóstico meteorológico; en un uso real habría que tomarla de un pronóstico, y el error sería algo mayor.\n"
            "- El modelo aprendió de pocos episodios de contaminación alta: en 2024–2025 solo el 1,4 % de las horas "
            "de Curva de Maroñas superó 100 µg/m³. Por eso **subestima los episodios de alta concentración**.\n"
            "- Solo se ofrecen momentos con 168 horas de PM2,5 completas antes del pronóstico y meteorología "
            "completa en las 24 horas siguientes."
        )
