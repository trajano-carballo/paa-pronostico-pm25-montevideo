"""Genera models/metadata.json: versiones, semilla y SHA-256 del modelo y de sus entradas.

Uso (desde la raíz del repo):  python scripts/generar_metadata.py
Incluye sin cambios el contenido de models/modelo_final_info.json (salida del notebook 07).
"""
from __future__ import annotations

import gzip
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from pm25.modelo import sha256  # noqa: E402

ENTRADAS = ["configs/modelo_final.json", "data/raw/pm25_original.csv.gz", "data/raw/meteorologia_original.csv",
            "data/processed/pm25_horario_preprocesado.csv", "data/processed/meteorologia_horaria_preprocesada.csv"]
RESULTADOS = ["results/predicciones_test_2026.csv.gz", "results/sensibilidad_metricas_globales.csv",
              "results/sensibilidad_rmse_por_horizonte.csv", "results/sensibilidad_predicciones.csv.gz"]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def filas(ruta: Path) -> int:
    abrir = gzip.open if ruta.suffix == ".gz" else open
    with abrir(ruta, "rt", encoding="utf-8") as f:
        return sum(1 for _ in f) - 1


def ficha(rel: str) -> dict:
    ruta = RAIZ / rel
    d = {"ruta": rel, "sha256": sha256(ruta), "bytes": ruta.stat().st_size}
    if ".csv" in ruta.name:
        d["filas"] = filas(ruta)
    return d


def main() -> None:
    info = json.loads((RAIZ / "models/modelo_final_info.json").read_text(encoding="utf-8"))
    cfg = json.loads((RAIZ / "configs/modelo_final.json").read_text(encoding="utf-8"))
    meta = {
        "descripcion": "Modelo final de pronóstico horario de PM2.5 (t+1 a t+24), entrenado una sola vez "
                       "con Curva de Maroñas 2024-2025 y evaluado sin reentrenar en enero-mayo de 2026.",
        "fecha_registro": date.today().isoformat(),
        "fecha_entrenamiento": "2026-10-23",
        "lugar_entrenamiento": "Google Colab (notebook 07)",
        "uso": "Es el modelo que usa el prototipo desplegado en el servidor de UTEC (archivo del 23/10/2026 21:08).",
        "origen": "notebooks/07_evaluacion_final.ipynb (sección 5: ajuste; sección 10: guardado)",
        "entorno_entrenamiento": "Google Colab (Linux)",
        "commit_artefactos": git("log", "-1", "--format=%H", "--", "models/modelo_final.joblib"),
        "semilla": info["semilla"],
        "versiones": info["versiones"],
        "hiperparametros": cfg["hiperparametros"],
        "modelo_final_info": info,
        "artefactos": {"modelo": ficha("models/modelo_final.joblib"),
                       "modelo_info": ficha("models/modelo_final_info.json")},
        "entradas": [ficha(r) for r in ENTRADAS],
        "resultados": [ficha(r) for r in RESULTADOS],
        "notas": [
            "fit_date del forecaster: 2026-10-24 00:05:55 UTC (2026-10-23 21:05 en Montevideo).",
            "Una nueva ejecución del notebook 07 el 2026-12-02 en Google Colab dio predicciones idénticas "
            "(SHA-256 de aquel archivo: f3bdd4434004d2958a0e5b0bae4b21d6b56140370051074d7a7509fb58c5ed29). "
            "El booster de XGBoost es idéntico byte a byte; solo cambian metadatos de skforecast "
            "(creation_date, fit_date y python_version).",
            "El modelo guardado es equivalente al del backtesting de la sección 4 del notebook 07: mismos datos, "
            "configuración y semilla (ver la sección 10 de ese notebook).",
            "XGBoost guarda el estado de su generador aleatorio (rng_state) en un formato que depende de la "
            "plataforma. En Windows, src/pm25/modelo.py lo adapta en memoria al cargar; no afecta las predicciones "
            "y el archivo no se modifica. En Linux (Colab, servidor) se carga directamente.",
        ],
    }
    salida = RAIZ / "models/metadata.json"
    salida.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Escrito {salida.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
