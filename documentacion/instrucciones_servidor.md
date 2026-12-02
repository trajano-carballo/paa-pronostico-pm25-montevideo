# Cómo correr la verificación final en el servidor de UTEC

**Objetivo:** dejar evidencia de una ejecución relevante en el servidor institucional (guía,
apartado 4.2). El job reproduce la evaluación final desde el modelo guardado, sin reentrenar:
corre las pruebas (`pytest`) y `scripts/verificar_resultados.py`, y guarda fecha, usuario,
commit, configuración, resultados y recursos usados.

Se usan los mismos lugares que en el run del 20/09 (`experiments/servidor/20260920_170006/`):
- workspace: `/srv/data-platform/grp01/workspace`;
- salidas: `/data/models/grp01`;
- imagen: `tensorflow_ngc_24.04_tf2_py3_mlcv.sif`.

> **Antes de empezar, confirmar** (quedaron como `TODO` en el `.sbatch`):
> - el nombre de la cola CPU del grupo grp01 (línea `--partition`);
> - la ruta de la imagen `.sif` en el servidor.

Tarda unos 5 minutos de cómputo: el pronóstico de todo el período de prueba lleva unos 2,5 min
por estación.

## 1. Entrar al servidor

```bash
# Usuario Estándar (desde tu PC)
ssh TU_USUARIO@DIRECCION_DEL_SERVIDOR
```

## 2. Bajar el repo en el workspace

La primera vez:

```bash
# Usuario Estándar (en el servidor)
cd /srv/data-platform/grp01/workspace
git clone https://github.com/trajano-carballo/paa-pronostico-pm25-montevideo.git
cd paa-pronostico-pm25-montevideo
git checkout v1.0-entrega-final      # o main, si el tag todavía no existe
```

Las veces siguientes:

```bash
# Usuario Estándar (en el servidor)
cd /srv/data-platform/grp01/workspace/paa-pronostico-pm25-montevideo
git fetch --tags && git checkout v1.0-entrega-final   # o: git checkout main && git pull
```

Si el repo es privado, `git clone` pide usuario y un *token* de GitHub en lugar de la contraseña.
No guardes el token en ningún archivo del repo.

## 3. Preparar el entorno de Python (una sola vez)

xgboost 3.4.1 necesita **Python 3.12 o superior**. Primero fijate qué versión hay en el
servidor y en la imagen:

```bash
# Usuario Estándar (en el servidor)
python3 --version
apptainer exec /RUTA/A/tensorflow_ngc_24.04_tf2_py3_mlcv.sif python3 --version   # o: singularity exec ...
```

Creá el entorno con un Python 3.12 o más nuevo (`python3.12` si existe; si no, `python3`):

```bash
# Usuario Estándar (en el servidor)
cd /srv/data-platform/grp01/workspace
python3.12 -m venv venv_pm25
venv_pm25/bin/python -m pip install --upgrade pip
venv_pm25/bin/python -m pip install -r paa-pronostico-pm25-montevideo/requirements.txt
```

- Si **la imagen** tiene Python 3.12 o más: creá el venv adentro de la imagen, anteponiendo
  `apptainer exec --bind /srv/data-platform/grp01/workspace /RUTA/A/LA/IMAGEN.sif` a los tres
  comandos de arriba.
- Si **la imagen tiene una versión anterior**: el job tiene que correr sin contenedor, con el
  venv del paso anterior. En el paso 4 lanzalo con `IMAGEN=ninguna`.

## 4. Lanzar el job

```bash
# Usuario Estándar (en el servidor)
cd /srv/data-platform/grp01/workspace/paa-pronostico-pm25-montevideo
mkdir -p /data/models/grp01/logs
sbatch scripts/servidor/verificacion_final.sbatch
# Si hay que correr sin contenedor:
# IMAGEN=ninguna sbatch --export=ALL scripts/servidor/verificacion_final.sbatch
# Si la imagen está en otra ruta:
# IMAGEN=/ruta/a/tensorflow_ngc_24.04_tf2_py3_mlcv.sif sbatch --export=ALL scripts/servidor/verificacion_final.sbatch
```

`sbatch` responde `Submitted batch job <JOB_ID>`. Anotá el número. Para ver el estado:

```bash
# Usuario Estándar (en el servidor)
squeue -u $USER
```

## 5. Juntar los resultados cuando termina

Cuando el job ya no aparece en `squeue`:

```bash
# Usuario Estándar (en el servidor)
cd /srv/data-platform/grp01/workspace/paa-pronostico-pm25-montevideo
bash scripts/servidor/recoger_resultados.sh <JOB_ID>
cat /data/models/grp01/runs/<FECHA_HORA>/run_info.txt
```

La carpeta `/data/models/grp01/runs/<FECHA_HORA>/` queda con:

| Archivo | Contenido |
|---|---|
| `run_info.txt` | fecha de inicio y fin, usuario, nodo, job, commit, tag, SHA-256 de la configuración y del modelo, semilla y resultado |
| `pytest.txt`, `junit.xml` | salida de las pruebas |
| `verificar_resultados.txt`, `verificacion.json` | métricas recalculadas vs. informe |
| `slurm.out`, `slurm.err` | salida estándar y de error del job |
| `sacct.txt` | duración, CPU, memoria y estado del job |
| `pip_freeze.txt`, `modelo_final.json`, `verificacion_final.sbatch` | entorno, configuración y script usados |

El resultado tiene que decir `resultado=OK`. Si dice `FALLA`, **no cambies nada**: guardá la
carpeta igual y avisale al equipo con el contenido de `pytest.txt` y `verificar_resultados.txt`.

## 6. Traer los resultados al repo

Desde tu PC, en la carpeta del repo:

```powershell
# Usuario Estándar (PowerShell, en tu PC)
git pull
scp -r TU_USUARIO@DIRECCION_DEL_SERVIDOR:/data/models/grp01/runs/<FECHA_HORA> experiments/servidor/
```

Revisá que no haya contraseñas ni tokens en los archivos (no debería haber). Después:

```powershell
# Usuario Estándar (PowerShell, en tu PC)
git add experiments/servidor/<FECHA_HORA>
git commit -m "Agregar evidencia del servidor: verificación final (job <JOB_ID>)"
git push
```

Por último, completá la fila de esa corrida en `experiments/servidor/README.md`, la fila E17 de
`experiments/registro_experimentos.md` y la fila del servidor en `tests/resultados/README.md`.
