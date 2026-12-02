"""Carga del modelo final entrenado (models/modelo_final.joblib), sin reentrenar."""
from __future__ import annotations

import hashlib
import json
import struct
import warnings
from pathlib import Path

import joblib

from .config import RUTA_METADATA, RUTA_MODELO


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def cargar_modelo(ruta: Path = RUTA_MODELO, ruta_metadata: Path | None = RUTA_METADATA,
                  cfg: dict | None = None, n_jobs: int | None = None):
    """Carga el forecaster guardado por el notebook 07.

    Si existe models/metadata.json, primero comprueba que el SHA-256 del archivo coincida
    con el registrado, para no usar por error un modelo distinto al de la evaluación final.
    Después comprueba las versiones y que el modelo coincida con la configuración congelada.
    Con `n_jobs` se fija la cantidad de hilos para predecir (el dashboard usa 1: servidor compartido).
    """
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el modelo: {ruta}")
    if ruta_metadata is not None and Path(ruta_metadata).exists():
        esperado = json.loads(Path(ruta_metadata).read_text(encoding="utf-8"))["artefactos"]["modelo"]["sha256"]
        obtenido = sha256(ruta)
        if obtenido != esperado:
            raise ValueError(f"El SHA-256 del modelo no coincide con metadata.json: {obtenido} != {esperado}")

    from .config import cargar_config
    cfg = cfg or cargar_config()
    verificar_versiones(cfg)
    f = cargar_joblib(ruta)
    validar_modelo(f, cfg)
    if n_jobs is not None:
        f.estimator.set_params(n_jobs=n_jobs)
    return f


def validar_modelo(f, cfg: dict) -> None:
    """El archivo tiene que ser un forecaster ajustado con la ventana y las exógenas de la configuración."""
    if not hasattr(f, "predict") or not getattr(f, "is_fitted", False):
        raise ValueError("El archivo no contiene un modelo entrenado")
    esperadas = list(cfg["exog_calendario"]) + list(cfg["exog_meteo"])
    if list(f.exog_names_in_) != esperadas or f.window_size != max(cfg["lags"]):
        raise ValueError("El modelo no coincide con la configuración congelada")


def verificar_versiones(cfg: dict) -> None:
    """Mismo criterio que app/pronostico/inferencia.py (el módulo desplegado).

    scikit-learn y skforecast tienen que ser las del entrenamiento. Con xgboost solo se avisa:
    el servidor de UTEC usa xgboost-cpu 3.2.0 y el modelo se entrenó con 3.4.1; se verificó que
    las predicciones son idénticas (tests/resultados/README.md).
    """
    import sklearn
    import skforecast
    import xgboost
    instaladas = {"skforecast": skforecast.__version__, "sklearn": sklearn.__version__, "xgboost": xgboost.__version__}
    distintas = {k: (v, instaladas[k]) for k, v in cfg.get("versiones", {}).items() if instaladas.get(k) != v}
    estrictas = {k: d for k, d in distintas.items() if k != "xgboost"}
    if estrictas:
        detalle = ", ".join(f"{k} {esp} (instalada {inst})" for k, (esp, inst) in estrictas.items())
        raise RuntimeError(f"Versiones distintas a las del entrenamiento: {detalle}")
    if "xgboost" in distintas:
        esp, inst = distintas["xgboost"]
        warnings.warn(f"xgboost {inst} instalada; el modelo se entrenó con {esp}. "
                      "Verificado: las predicciones son idénticas con xgboost 3.2.0.", UserWarning, stacklevel=2)


def cargar_joblib(ruta: Path):
    """joblib.load con compatibilidad Linux -> Windows para el modelo de XGBoost (ver abajo)."""
    import xgboost
    try:
        return joblib.load(ruta)
    except xgboost.core.XGBoostError as e:
        if "corrupted" not in str(e):
            raise
        # El modelo se serializó en Linux (Google Colab). XGBoost guarda el estado de su
        # generador aleatorio (rng_state) en un formato que depende de la biblioteca estándar
        # de C++ de cada plataforma, y la versión para Windows no puede leer el de Linux.
        # Ese estado solo se usa al entrenar (subsample/colsample), no al predecir: se
        # reemplaza en memoria por uno válido en esta plataforma. El archivo no se modifica,
        # y scripts/verificar_resultados.py comprueba que las predicciones son idénticas.
        warnings.warn("Modelo serializado en otra plataforma: se adapta rng_state de XGBoost al cargarlo "
                      "(no afecta las predicciones).", RuntimeWarning, stacklevel=2)
        return _cargar_con_rng_local(ruta)


# --- Compatibilidad Linux -> Windows (solo se usa si la carga normal falla) -------------------

def _string_ubjson(raw: bytes, clave: bytes) -> tuple[int, int]:
    """Devuelve (inicio, fin) del valor string UBJSON que sigue a `clave`."""
    i = raw.index(clave) + len(clave)
    if raw[i:i + 1] != b"S":
        raise ValueError("Formato inesperado del booster serializado")
    tipos = {b"i": (">b", 1), b"U": (">B", 1), b"I": (">h", 2), b"l": (">i", 4), b"L": (">q", 8)}
    fmt, n = tipos[raw[i + 1:i + 2]]
    largo = struct.unpack(fmt, raw[i + 2:i + 2 + n])[0]
    inicio = i + 2 + n
    return i, inicio + largo


def _rng_state_local() -> bytes:
    import numpy as np
    import xgboost as xgb
    b = xgb.train({"nthread": 1}, xgb.DMatrix(np.zeros((2, 1)), label=[0.0, 1.0]), num_boost_round=1)
    raw = bytes(b.__getstate__()["handle"])
    i, fin = _string_ubjson(raw, b"rng_state")
    return raw[i:fin]


def _cargar_con_rng_local(ruta: Path):
    import xgboost.core as xc

    nuevo = _rng_state_local()
    original = xc.Booster.__setstate__

    def setstate(self, state):
        raw = bytes(state["handle"])
        i, fin = _string_ubjson(raw, b"rng_state")
        state = dict(state, handle=bytearray(raw[:i] + nuevo + raw[fin:]))
        return original(self, state)

    xc.Booster.__setstate__ = setstate
    try:
        return joblib.load(ruta)
    finally:
        xc.Booster.__setstate__ = original
