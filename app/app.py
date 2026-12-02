"""Prototipo: módulo «Pronóstico PM2,5» ejecutable por separado (sin PostgreSQL ni MongoDB).

En el servidor de UTEC este módulo está integrado al dashboard del PID, que lo importa y llama a
mostrar_pronostico(). Acá se ejecuta solo, con los artefactos del repo y sin reentrenar:

    streamlit run app/app.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "app"))   # paquete pronostico/
sys.path.insert(0, str(RAIZ / "src"))   # compatibilidad de carga del modelo en Windows

import streamlit as st  # noqa: E402

st.set_page_config(page_title="Pronóstico PM2,5 - Montevideo", layout="wide")

from pronostico.vista import mostrar_pronostico  # noqa: E402

mostrar_pronostico()
