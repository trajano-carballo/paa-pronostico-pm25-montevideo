"""Reproduce la evaluación final desde el modelo guardado, sin reentrenar, y la compara con el informe.

Uso (desde la raíz del repo):
    python scripts/verificar_resultados.py [--salida DIR]

Qué hace:
1. Carga models/modelo_final.joblib (control de SHA-256 contra models/metadata.json).
2. Para cada estación pronostica t+1..t+24 desde cada origen del período de prueba que tiene la
   ventana de 168 h y la meteorología de 24 h completas (mismos criterios que el notebook 07).
3. Recalcula los casos comunes (horas con valor real, no interpolado) y el MAE y RMSE de:
   - XGBoost final: predicciones recién calculadas con el modelo guardado;
   - persistencia estacional: recalculada desde la serie (valor de 24 h antes);
   - lineal + hora: no tiene modelo guardado y reentrenarlo no corresponde; se usan sus
     predicciones de results/predicciones_test_2026.csv.gz.
4. Compara con los valores del informe (tolerancia 0,01) y con las predicciones guardadas.
Sale con código 1 si algo no coincide.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from pm25 import Recursos, origenes_disponibles, predecir  # noqa: E402
from pm25.config import RUTA_PREDICCIONES, TZ  # noqa: E402
from pm25.inferencia import armar_entrada  # noqa: E402
from pm25.modelo import sha256  # noqa: E402

TOL = 0.01
XGB, LIN, PER = "XGB + meteo (final)", "Lineal + hora", "Persistencia estacional"
# Valores del informe final (evaluación sobre enero-mayo de 2026).
ESPERADO = {
    "Curva de Maroñas": {"casos": 78840, XGB: (6.84, 13.72), LIN: (8.29, 15.77), PER: (9.31, 20.34)},
    "Museo Romántico": {"casos": 74094, XGB: (5.66, 10.49), LIN: (6.56, 12.25), PER: (6.35, 15.98)},
}
H = pd.Timedelta(hours=1)


def leer_guardadas() -> pd.DataFrame:
    p = pd.read_csv(RUTA_PREDICCIONES)
    for c in ("hora", "origen"):
        p[c] = pd.to_datetime(p[c], utc=True).dt.tz_convert(TZ)
    return p


def evaluar(estacion: str, rec: Recursos, guardadas: pd.DataFrame) -> tuple[dict, dict]:
    s = rec.series[estacion]
    filas = []
    t0 = time.time()
    for o in origenes_disponibles(estacion, rec):
        ventana, exog = armar_entrada(estacion, o, rec)
        p = predecir(rec.modelo, ventana, exog, rec.cfg)
        p["origen"] = o
        filas.append(p)
    T = pd.concat(filas).rename(columns={"pm25_pronostico": XGB})
    segundos = time.time() - t0
    T[PER] = s["pm25_modelo"].reindex(T.index - 24 * H).to_numpy()
    T["real"] = s["pm25"].reindex(T.index).to_numpy()

    g = guardadas[guardadas["estacion"] == estacion].set_index(["origen", "h"])
    clave = pd.MultiIndex.from_arrays([T["origen"], T["h"]])
    T[LIN] = g[LIN].reindex(clave).to_numpy()
    T["xgb_guardado"] = g[XGB].reindex(clave).to_numpy()
    T["comun_guardado"] = g["comun"].reindex(clave).fillna(False).astype(bool).to_numpy()

    C = T[T["real"].notna() & T[[XGB, LIN, PER]].notna().all(axis=1)]
    metricas = {}
    for m in (XGB, LIN, PER):
        e = C[m] - C["real"]
        metricas[m] = (float(e.abs().mean()), float(np.sqrt((e ** 2).mean())))

    controles = {
        "origenes": int(T["origen"].nunique()),
        "segundos_pronostico": round(segundos, 1),
        "max_dif_xgb_vs_guardado": float((T[XGB] - T["xgb_guardado"]).abs().max()),
        "casos_comunes_guardados": int(g["comun"].sum()),
        "mismos_casos_que_guardados": bool(len(C) == int(g["comun"].sum()) and C["comun_guardado"].all()),
    }
    return {"casos": len(C), **metricas}, controles


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--salida", type=Path, help="carpeta donde guardar verificacion.json")
    ap.add_argument("--modelo", type=Path,
                    help="otro .joblib a verificar (sin control de SHA-256); por defecto, models/modelo_final.joblib")
    args = ap.parse_args()

    warnings.simplefilter("ignore")
    if args.modelo:
        from pm25 import cargar_modelo
        print(f"Modelo: {args.modelo}  sha256={sha256(args.modelo)}")
        rec = Recursos.cargar(modelo=cargar_modelo(args.modelo, ruta_metadata=None))
    else:
        rec = Recursos.cargar()
    guardadas = leer_guardadas()
    ok_global, reporte = True, {}
    for est, esp in ESPERADO.items():
        obt, ctrl = evaluar(est, rec, guardadas)
        print(f"\n== {est} ==  orígenes: {ctrl['origenes']}  ({ctrl['segundos_pronostico']} s)")
        filas = []
        ok_casos = obt["casos"] == esp["casos"]
        print(f"Casos comunes: {obt['casos']} (esperado {esp['casos']}) {'OK' if ok_casos else 'NO COINCIDE'}")
        ok_global &= ok_casos
        for m in (XGB, LIN, PER):
            for i, nombre in enumerate(("MAE", "RMSE")):
                v, e = obt[m][i], esp[m][i]
                ok = abs(v - e) <= TOL
                ok_global &= ok
                filas.append({"modelo": m, "métrica": nombre, "calculado": round(v, 4), "informe": e,
                              "diferencia": round(v - e, 4), "resultado": "OK" if ok else "NO COINCIDE"})
        print(pd.DataFrame(filas).to_string(index=False))
        ok_pred = ctrl["max_dif_xgb_vs_guardado"] < 1e-6 and ctrl["mismos_casos_que_guardados"]
        ok_global &= ok_pred
        print(f"Predicciones XGBoost vs. results/: máx. |dif| = {ctrl['max_dif_xgb_vs_guardado']:.2e}; "
              f"mismos casos comunes: {ctrl['mismos_casos_que_guardados']} -> {'OK' if ok_pred else 'NO COINCIDE'}")
        reporte[est] = {"metricas": filas, "casos": obt["casos"], "casos_esperados": esp["casos"], **ctrl}

    print("\nRESULTADO:", "TODO COINCIDE" if ok_global else "HAY DIFERENCIAS (no se ajustó nada)")
    if args.salida:
        args.salida.mkdir(parents=True, exist_ok=True)
        (args.salida / "verificacion.json").write_text(
            json.dumps({"ok": bool(ok_global), "tolerancia": TOL, "estaciones": reporte}, ensure_ascii=False, indent=2),
            encoding="utf-8")
    return 0 if ok_global else 1


if __name__ == "__main__":
    sys.exit(main())
