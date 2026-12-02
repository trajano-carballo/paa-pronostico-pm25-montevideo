#!/bin/bash
# Verificación final en el servidor de UTEC (cola CPU del grupo grp01).
# Reproduce la evaluación final desde el modelo guardado, sin reentrenar:
#   1) pytest -v  (pruebas del pipeline de inferencia)
#   2) scripts/verificar_resultados.py  (MAE/RMSE del informe, tolerancia 0,01)
# Guarda todo en  $DIR_SALIDAS/runs/<fecha_hora>/  y después se copia al repo en
# experiments/servidor/<fecha_hora>/ (ver documentacion/instrucciones_servidor.md).
#
#SBATCH --job-name=grp01_cpu_verificacion_final_pm25
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --output=/data/models/grp01/logs/%x_%j.out
#SBATCH --error=/data/models/grp01/logs/%x_%j.err
# TODO: confirmar el nombre de la cola CPU del grupo y descomentar la línea siguiente.
##SBATCH --partition=NOMBRE_DE_LA_COLA_CPU

set -o pipefail

WORKSPACE=/srv/data-platform/grp01/workspace
REPO="$WORKSPACE/paa-pronostico-pm25-montevideo"
DIR_SALIDAS=/data/models/grp01
# TODO: confirmar la ruta de la imagen en el servidor (la misma del run 20260920_170006).
IMAGEN="${IMAGEN:-$WORKSPACE/tensorflow_ngc_24.04_tf2_py3_mlcv.sif}"
VENV="$WORKSPACE/venv_pm25"          # se crea una vez, ver instrucciones (paso 3)
SEMILLA=42

RUN_ID=$(date +%Y%m%d_%H%M%S)
OUT="$DIR_SALIDAS/runs/$RUN_ID"
mkdir -p "$OUT" "$DIR_SALIDAS/logs"
echo "$OUT" > "$DIR_SALIDAS/runs/job_${SLURM_JOB_ID:-local}.txt"
INICIO=$(date '+%Y-%m-%d %H:%M:%S %z')

cd "$REPO" || { echo "No existe $REPO" >&2; exit 1; }

# Contenedor: apptainer o singularity, lo que haya en el nodo.
CONT=$(command -v apptainer || command -v singularity || true)
if [ -n "$CONT" ] && [ -f "$IMAGEN" ]; then
  EJECUTAR=("$CONT" exec --bind "$WORKSPACE","$DIR_SALIDAS" "$IMAGEN")
  ENTORNO="contenedor $(basename "$IMAGEN")"
else
  EJECUTAR=()
  ENTORNO="sin contenedor (no se encontró apptainer/singularity o la imagen)"
fi
PY="$VENV/bin/python"

"${EJECUTAR[@]}" "$PY" - <<'EOF' || { echo "Se necesita Python >= 3.12 (xgboost 3.4.1)" >&2; exit 2; }
import sys; assert sys.version_info >= (3, 12), sys.version
EOF

export PYTHONHASHSEED=$SEMILLA PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-4}

"${EJECUTAR[@]}" "$PY" -m pytest -v --junitxml="$OUT/junit.xml" > "$OUT/pytest.txt" 2>&1
RC_TESTS=$?
"${EJECUTAR[@]}" "$PY" scripts/verificar_resultados.py --salida "$OUT" > "$OUT/verificar_resultados.txt" 2>&1
RC_VERIF=$?

FIN=$(date '+%Y-%m-%d %H:%M:%S %z')
"${EJECUTAR[@]}" "$PY" -m pip freeze > "$OUT/pip_freeze.txt" 2>/dev/null
cp configs/modelo_final.json "$OUT/"
cp "$0" "$OUT/verificacion_final.sbatch" 2>/dev/null || cp scripts/servidor/verificacion_final.sbatch "$OUT/"

if [ $RC_TESTS -eq 0 ] && [ $RC_VERIF -eq 0 ]; then RESULTADO="OK"; else RESULTADO="FALLA"; fi

cat > "$OUT/run_info.txt" <<EOF
run_id=$RUN_ID
tarea=verificacion final: pytest + scripts/verificar_resultados.py (sin reentrenar)
usuario=$USER
nodo=$(hostname)
slurm_job_id=${SLURM_JOB_ID:-}
slurm_job_name=${SLURM_JOB_NAME:-}
slurm_particion=${SLURM_JOB_PARTITION:-}
cpus=${SLURM_CPUS_PER_TASK:-}
inicio=$INICIO
fin=$FIN
entorno=$ENTORNO
python=$("${EJECUTAR[@]}" "$PY" --version 2>&1)
repo=$REPO
commit=$(git rev-parse HEAD)
rama_o_tag=$(git describe --tags --always 2>/dev/null) ($(git rev-parse --abbrev-ref HEAD))
cambios_sin_commit=$(git status --porcelain | wc -l)
configuracion=configs/modelo_final.json sha256=$(sha256sum configs/modelo_final.json | cut -d' ' -f1)
modelo=models/modelo_final.joblib sha256=$(sha256sum models/modelo_final.joblib | cut -d' ' -f1)
semilla=$SEMILLA
salida=$OUT
pytest_exit=$RC_TESTS
pytest_resumen=$(tail -n 1 "$OUT/pytest.txt")
verificacion_exit=$RC_VERIF
verificacion_resumen=$(grep '^RESULTADO' "$OUT/verificar_resultados.txt")
resultado=$RESULTADO
EOF

cat "$OUT/run_info.txt"
[ "$RESULTADO" = "OK" ]
