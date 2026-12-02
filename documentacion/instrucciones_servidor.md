# Cómo correr la verificación final en el servidor de UTEC

**Objetivo:** dejar evidencia de una ejecución relevante en el servidor institucional (guía,
apartado 4.2). El job reproduce la evaluación final desde el modelo guardado, **sin reentrenar**:
corre las pruebas (`pytest`) y `scripts/verificar_resultados.py`, y guarda la fecha, el usuario,
el job, el commit, la configuración y el resultado.

Se usa el mismo mecanismo que en los jobs anteriores del grupo (ver
`experiments/servidor/scripts/train_modelo_base_pm25.py`, jobs 122 y 134):

- el script se copia a **`/app/train/`** en el JupyterLab del servidor;
- se lanza con **`submit_cpu nombre_script.py`**, que crea la solicitud. El sistema genera el
  `.sbatch` solo y lo envía a la cola `cpu`, con 4 CPU, 12 GB y hasta 4 h. El script corre en la
  imagen `tensorflow_ngc_24.04_tf2_py3_mlcv.sif`;
- los logs quedan en **`/app/train/outputs/logs/`** y los resultados en
  **`/app/train/outputs/runs/<fecha_hora>/`**.

La imagen trae **Python 3.10**, y xgboost 3.4.1 exige 3.12. Por eso el script instala, solo si
faltan, **xgboost-cpu 3.2.0** (la misma versión que usa el dashboard del servidor),
scikit-learn 1.6.1, skforecast 0.24.0, pytest y un **pyarrow compatible con NumPy 2** (el de la
imagen está compilado con NumPy 1.x y daba el aviso `_ARRAY_API not found` en el job 142). Los
instala en una carpeta propia, **`/app/train/outputs/.libs_pm25`**, sin tocar los paquetes de la
imagen ni los de otros trabajos. Con xgboost 3.2.0 se verificó que las predicciones son
idénticas (`tests/resultados/README.md`).

**Permisos:** el código del repo (`.repo_pm25`) y los paquetes (`.libs_pm25`) se guardan dentro de
`/app/train/outputs/` (en el job: `/outputs/`), la misma carpeta donde el job ya escribe sus
resultados. No hace falta crear carpetas ni cambiar permisos. En la primera corrida con esta versión
del script se instalan los paquetes de nuevo (unos minutos). El job 141 había fallado porque
`/work/train/.repo_pm25` no se podía crear; las carpetas que se crearon a mano en `/work/train/`
ya no se usan.

El script baja el código del repo desde GitHub en un commit fijo: el del tag
`v1.0-entrega-final` o, si todavía no existe, el último de `main`. Así queda registrado qué
commit se verificó.

## 1. Copiar el script a `/app/train/`

En el JupyterLab del servidor, abrí una **Terminal** (*File → New → Terminal*):

```bash
# Usuario Estándar (Terminal de JupyterLab en el servidor)
cd /app/train
curl -fsSLO https://raw.githubusercontent.com/trajano-carballo/paa-pronostico-pm25-montevideo/main/scripts/servidor/verificacion_final_pm25.py
ls -l verificacion_final_pm25.py
```

Este enlace funciona cuando el script ya está en `main`, después del merge. Antes, subilo con el
botón *Upload* de JupyterLab desde `scripts/servidor/` del repo.

## 2. Lanzar el job

```bash
# Usuario Estándar (Terminal de JupyterLab en el servidor)
submit_cpu verificacion_final_pm25.py
```

`submit_cpu` responde *"Solicitud CPU creada para el grupo grp01"* y muestra el archivo de
solicitud. El sistema la toma solo.

## 3. Seguir el job

```bash
# Usuario Estándar (Terminal de JupyterLab en el servidor)
ls -lt /app/train/outputs/logs/ | head
tail -f /app/train/outputs/logs/grp01_cpu_verificacion_final_pm25_<JOB_ID>.out   # Ctrl+C para salir
```

Tarda unos 10 minutos. La primera vez se suma la instalación de los paquetes; las siguientes se
reutilizan. El log termina con `Verificación finalizada: OK`.

## 4. Revisar el resultado

```bash
# Usuario Estándar (Terminal de JupyterLab en el servidor)
ls -lt /app/train/outputs/runs/ | head -3
cat /app/train/outputs/runs/<FECHA_HORA>/run_info.txt
```

| Archivo | Contenido |
|---|---|
| `run_info.txt` | fecha de inicio y fin, usuario (si `USER` está vacío, el nombre del uid, el uid o `grp01`), uid, nodo, job, ruta del log de Slurm (`slurm_log_file`), `cuda_visible_devices`, Python y versiones, ref y commit, SHA-256 de la configuración y del modelo, semilla y resultado |
| `pytest.txt`, `junit.xml` | salida de las pruebas |
| `verificar_resultados.txt`, `verificacion.json` | métricas recalculadas vs. informe |
| `pip_freeze.txt`, `modelo_final.json` | paquetes usados y configuración |

Tiene que decir `resultado=OK`, `pytest_originales_prototipo=12 de 12 pasan` y
`verificacion_resumen=RESULTADO: TODO COINCIDE`. Si `usuario=` no muestra tu nombre, no pasa nada: el
responsable es el grupo grp01 (quien lanzó el job). Si dice `FALLA`, **no cambies nada**: traé la carpeta igual y
avisale al equipo con `pytest.txt` y `verificar_resultados.txt`.

## 5. Traer las evidencias al repo

Descargá a tu PC, desde el explorador de JupyterLab:
- la carpeta `/app/train/outputs/runs/<FECHA_HORA>/`;
- el log `/app/train/outputs/logs/grp01_cpu_verificacion_final_pm25_<JOB_ID>.out`;
- el `.sbatch` generado (`/app/train/outputs/slurm_jobs/grp01_cpu_verificacion_final_pm25_*.sbatch`);
- el archivo de solicitud `grp01_verificacion_final_pm25_<fecha>.cpu` (lo crea `submit_cpu` en
  `/app/train/requests/`; después de tomarlo, el sistema lo mueve).

Ponelos juntos en `experiments/servidor/<FECHA_HORA>/`, igual que los jobs anteriores, y
subilos desde una rama nueva:

```powershell
# Usuario Estándar (PowerShell, en tu PC, dentro del repo)
git switch main
git pull
git switch -c evidencia-servidor-verificacion
git add experiments/servidor/<FECHA_HORA>
git commit -m "Agregar evidencia del servidor: verificación final (job <JOB_ID>)"
git push -u origin evidencia-servidor-verificacion
```

Por último, completá la fila de esa corrida en `experiments/servidor/README.md`, la fila E17 de
`experiments/registro_experimentos.md` y la fila del servidor en `tests/resultados/README.md`.
