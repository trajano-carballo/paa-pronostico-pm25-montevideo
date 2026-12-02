"""Carga del modelo y de los artefactos (guía 4.5: carga del modelo y artefactos)."""
import json

import pytest

from pm25 import cargar_config, cargar_modelo
from pm25.config import RUTA_CONFIG, RUTA_METADATA, RUTA_MODELO, columnas_exogenas
from pm25.modelo import sha256

RAIZ = RUTA_CONFIG.parents[1]


def test_configuracion_congelada():
    cfg = cargar_config()
    assert cfg["lags"] == list(range(1, 25)) + [48, 168]
    assert cfg["steps"] == 24
    assert cfg["semilla"] == 42
    assert columnas_exogenas(cfg) == ["hora", "temperatura", "humedad", "velocidad_viento_ms",
                                      "viento_u", "viento_v", "visibilidad_km"]


def test_configuracion_incompleta_falla(tmp_path):
    ruta = tmp_path / "cfg.json"
    ruta.write_text(json.dumps({"lags": [1]}), encoding="utf-8")
    with pytest.raises(ValueError, match="Faltan claves"):
        cargar_config(ruta)


def test_hashes_de_metadata_coinciden():
    meta = json.loads(RUTA_METADATA.read_text(encoding="utf-8"))
    assert sha256(RUTA_MODELO) == meta["artefactos"]["modelo"]["sha256"]
    for e in meta["entradas"] + meta["resultados"]:
        assert sha256(RAIZ / e["ruta"]) == e["sha256"], e["ruta"]


def test_metadata_respeta_modelo_final_info():
    meta = json.loads(RUTA_METADATA.read_text(encoding="utf-8"))
    info = json.loads((RAIZ / "models/modelo_final_info.json").read_text(encoding="utf-8"))
    assert meta["modelo_final_info"] == info
    assert meta["semilla"] == info["semilla"] == 42


def test_modelo_cargado_coincide_con_la_configuracion(rec):
    m, cfg = rec.modelo, rec.cfg
    assert type(m).__name__ == "ForecasterRecursive"
    assert type(m.estimator).__name__ == "XGBRegressor"
    assert list(m.lags) == cfg["lags"]
    assert m.window_size == max(cfg["lags"])
    assert list(m.exog_names_in_) == columnas_exogenas(cfg)
    assert m.is_fitted
    params = m.estimator.get_params()
    for k, v in cfg["hiperparametros"].items():
        assert params[k] == v


def test_src_sklearn_distinto_falla():
    from pm25.modelo import verificar_versiones
    cfg = cargar_config()
    with pytest.raises(RuntimeError, match="Versiones distintas"):
        verificar_versiones({**cfg, "versiones": {**cfg["versiones"], "sklearn": "0.0.0"}})


def test_src_xgboost_distinto_solo_avisa():
    from pm25.modelo import verificar_versiones
    cfg = cargar_config()
    with pytest.warns(UserWarning, match="xgboost"):
        verificar_versiones({**cfg, "versiones": {**cfg["versiones"], "xgboost": "0.0.0"}})


def test_modelo_inexistente_falla(tmp_path):
    with pytest.raises(FileNotFoundError):
        cargar_modelo(tmp_path / "no_existe.joblib")


def test_modelo_con_hash_distinto_falla(tmp_path):
    meta = tmp_path / "metadata.json"
    meta.write_text(json.dumps({"artefactos": {"modelo": {"sha256": "0" * 64}}}), encoding="utf-8")
    with pytest.raises(ValueError, match="SHA-256"):
        cargar_modelo(RUTA_MODELO, meta)
