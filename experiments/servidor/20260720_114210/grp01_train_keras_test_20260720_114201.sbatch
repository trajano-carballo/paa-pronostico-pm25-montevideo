#!/bin/bash
#SBATCH --job-name=grp01_train_keras_test
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=12G
#SBATCH --time=02:00:00
#SBATCH --output=/data/models/grp01/logs/grp01_train_keras_test_%j.out

set -e

GROUP_ID="grp01"
WORKSPACE="/srv/data-platform/grp01/workspace"
OUTPUTS="/data/models/grp01"
IMAGE="/opt/apptainer-images/tensorflow_ngc_24.04_tf2_py3_mlcv.sif"
SCRIPT_NAME="train_keras_test.py"

echo "================================="
echo " Entrenamiento enviado por Slurm"
echo " Grupo: ${GROUP_ID}"
echo " Host: $(hostname)"
echo " Job ID: ${SLURM_JOB_ID}"
echo " Script: ${SCRIPT_NAME}"
echo " Workspace: ${WORKSPACE}"
echo " Outputs: ${OUTPUTS}"
echo " Imagen: ${IMAGE}"
echo " Partición: gpu"
echo " GPU solicitada: gpu:1"
echo " CPUs asignadas: ${SLURM_CPUS_PER_TASK}"
echo " Memoria solicitada: 12G"
echo " Tiempo máximo: 02:00:00"
echo " CUDA_VISIBLE_DEVICES: ${CUDA_VISIBLE_DEVICES}"
echo " Inicio: $(date)"
echo "================================="

nvidia-smi

apptainer exec --nv \
  --bind "${WORKSPACE}:/work" \
  --bind "${OUTPUTS}:/outputs" \
  "${IMAGE}" \
  python "/work/train/${SCRIPT_NAME}"

echo "================================="
echo " Entrenamiento finalizado"
echo " Fin: $(date)"
echo " Resultados en: ${OUTPUTS}"
echo "================================="
