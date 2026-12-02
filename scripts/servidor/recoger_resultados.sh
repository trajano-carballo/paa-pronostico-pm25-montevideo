#!/bin/bash
# Se corre en el servidor DESPUÉS de que terminó el job:  bash scripts/servidor/recoger_resultados.sh <JOB_ID>
# Copia el .out/.err de Slurm y el resumen de sacct (duración y recursos) a la carpeta del run.
set -euo pipefail
JOB_ID="$1"
DIR_SALIDAS=/data/models/grp01
OUT=$(cat "$DIR_SALIDAS/runs/job_${JOB_ID}.txt")

cp "$DIR_SALIDAS"/logs/*_"${JOB_ID}".out "$OUT/slurm.out"
cp "$DIR_SALIDAS"/logs/*_"${JOB_ID}".err "$OUT/slurm.err"
sacct -j "$JOB_ID" --format=JobID,JobName%40,User,Partition,State,ExitCode,Start,End,Elapsed,AllocCPUS,TotalCPU,MaxRSS,ReqMem,NodeList \
  > "$OUT/sacct.txt"
echo "Listo: $OUT"
ls -la "$OUT"
