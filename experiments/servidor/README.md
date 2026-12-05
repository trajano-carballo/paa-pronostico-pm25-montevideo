# Evidencias del servidor institucional (UTEC)

La guía (apartado 4.2) pide usar el servidor en cada entrega técnica, con logs que permitan
identificar la fecha, el usuario, la tarea y el resultado, y relacionarlos con scripts,
configuraciones y artefactos.

> **Nota:** El 05/12/2026 se reescribió el historial para eliminar datos personales de una versión anterior del informe; por eso los SHA citados en los registros originales del servidor (.out, run_info.txt) corresponden a commits previos a esa reescritura.

**Cómo se lanzan los jobs en el servidor:**
1. El script se copia a `/app/train/` en JupyterLab y se ejecuta `submit_cpu nombre_script.py`
   (o `submit_gpu`).
2. Eso crea una solicitud. El sistema genera el `.sbatch` (`outputs/slurm_jobs/`) y lo envía a Slurm.
3. El script corre en la imagen Apptainer `/opt/apptainer-images/tensorflow_ngc_24.04_tf2_py3_mlcv.sif`,
   con el workspace montado en `/work` y las salidas en `/outputs` (`/data/models/grp01`).
4. Los logs quedan en `outputs/logs/` y los resultados en `outputs/runs/<fecha_hora>/`.

Las herramientas `submit_cpu` y `submit_gpu` están copiadas en [`herramientas_servidor/`](herramientas_servidor/), y los
scripts que corrieron, en [`scripts/`](scripts/).

**Responsable de todos los jobs:** grupo grp01. César Carballo los lanzó.

> **Nota sobre `usuario=` vacío:** en el `run_info.txt` del job 142 el campo `usuario=` quedó vacío, porque dentro del contenedor la variable `USER` no está definida. El responsable es **César Carballo (grupo grp01)**. El archivo no se editó: se conserva tal como lo generó el servidor. Las corridas nuevas del script ya cubren ese caso (usan el uid o `grp01`).

## Jobs

| Job | Fecha (hora de Montevideo) | Tarea | Script | Imagen | Recursos (pedidos / usados) | Resultado | Carpeta |
|---|---|---|---|---|---|---|---|
| 15 | 2026-07-20 11:42:02 → 11:42:14 | Prueba básica del servidor (**Entregable 1**): TensorFlow con GPU sobre datos aleatorios | [`train_keras_test.py`](scripts/train_keras_test.py) (`submit_gpu`) | tensorflow_ngc_24.04_tf2_py3_mlcv.sif | Partición `gpu`, 1 GPU (NVIDIA L4), 4 CPU, 12 GB, máx. 2 h / 12 s | OK. TensorFlow 2.15.0 detectó la GPU; 3 épocas; loss 0,0907 y MAE 0,2541 (datos aleatorios, solo prueba de entorno). Versiones de la imagen: numpy 1.24.4, pandas 1.5.3, scikit-learn 1.2.0. | [`20260720_114210/`](20260720_114210/) |
| 121 | 2026-09-20 16:51:02 → 16:51:03 | Línea base del Entregable 2 (primer intento) | [`train_modelo_base_pm25.py`](scripts/train_modelo_base_pm25.py) (`submit_cpu`) | ídem | Partición `cpu`, 4 CPU, 12 GB, máx. 4 h / 1 s | **Sin resultados:** el log no muestra "Entrenamiento iniciado" y no se creó carpeta de resultados. El log no registra la causa. | [`20260920_165101_job121_sin_resultados/`](20260920_165101_job121_sin_resultados/) |
| 122 | 2026-09-20 17:00:01 → 17:00:23 | Línea base del **Entregable 2**: SGD con rezagos 1, 2, 3, 24 y 48, horizonte 24, semilla 2026 | ídem | ídem | Partición `cpu`, 4 CPU, 12 GB, máx. 4 h / 22 s | OK. Backtesting 2025: SGD 10,634 / 18,652 vs. persistencia 11,211 / 23,219. Validación 2026, temporal: SGD 9,387 / 16,280 vs. persistencia 9,307 / 19,986. Espacial: SGD 7,596 / 12,233 vs. persistencia 6,208 / 15,373. | [`20260920_170006/`](20260920_170006/) |
| 134 | 2026-09-20 21:06:01 → 21:06:09 | Repetición del job 122 (control de reproducibilidad) | ídem | ídem | Partición `cpu`, 4 CPU, 12 GB, máx. 4 h / 8 s | OK. **Resultados idénticos** al job 122: los cuatro CSV son iguales byte a byte. | [`20260920_210605/`](20260920_210605/) |
| 141 | 2026-12-02 18:07:02 | **Verificación final**, primer intento | [`verificacion_final_pm25.py`](../../scripts/servidor/verificacion_final_pm25.py) (`submit_cpu`) | ídem | Partición `cpu`, 4 CPU, 12 GB, máx. 4 h / unos segundos | **Falló por permisos:** `PermissionError: [Errno 13] Permission denied: '/work/train/.repo_pm25'` al descargar el repo. No hubo resultados. Se crearon las carpetas como `root` con `chmod 777` y se relanzó (job 142). | [`20261202_180701_job141_fallo_permisos/`](20261202_180701_job141_fallo_permisos/) |
| 142 | 2026-12-02 18:12:02 → 18:14:06 | **Verificación final** (entrega final): `pytest` + `scripts/verificar_resultados.py` con el modelo guardado, sin reentrenar | [`verificacion_final_pm25.py`](../../scripts/servidor/verificacion_final_pm25.py) (`submit_cpu`) | ídem | Partición `cpu`, 4 CPU, 12 GB, máx. 4 h / 2 min 4 s | **OK.** 49 de 49 pruebas (12 de 12 originales), con xgboost-cpu 3.2.0 y Python 3.10.12. Verificación: `TODO COINCIDE` (78.840 y 74.094 casos comunes, mismas métricas del informe, diferencia máxima con las predicciones guardadas 1,4e-14). Commit verificado: `45d80b0` (`main`). | [`20261202_181202/`](20261202_181202/) |

MAE / RMSE en µg/m³. Los jobs 141 y 142 son de la **entrega final** y verifican el modelo final; los jobs 121, 122 y 134 son **históricos** del Entregable 2: no son el modelo
final, y usan otra semilla y criterios de preprocesamiento anteriores. No se actualizan.
`train_modelo_base_pm25.py` leía columnas (`timestamp`, `evaluable`) que el CSV preprocesado
actual ya no tiene, así que hoy no correría sin cambios.

## Prototipo desplegado en el servidor

El módulo «Pronóstico PM2,5» corre dentro del dashboard del Proyecto de Ingeniería de Datos (PID),
hecho con Streamlit y alojado en el servidor de UTEC (JupyterLab, `/app/proyecto-bdd`). El
dashboard lo importa y llama a `mostrar_pronostico()` (líneas ≈17–27 y ≈1325 de `dashboard/app.py`).

| Dato | Valor |
|---|---|
| Repo del PID | <https://git.utec.edu.uy/santiago.paulo/proyecto-bdd.git> |
| Último commit del PID en el servidor | `f4b2b3f3c9486f82c99543b5b5097e5a70d7bfbe` (2026-06-16 19:20:54 −03), anterior al módulo |
| Estado git en el servidor | `pronostico/` **sin seguimiento** (`??`); `dashboard/app.py`, `dashboard/requirements.txt` y `etl/config.py` modificados sin commit |
| Fechas de despliegue | 23/10/2026 21:00–21:08: artefactos y modelo (`modelo_final.joblib`, 21:08). 24/10/2026: `inferencia.py` (08:00), `dashboard/requirements.txt` (08:12), `tests/test_inferencia.py` (08:14), `dashboard/app.py` (08:20) y `vista.py` (11:46) |
| Modelo que usa | `modelo_final.joblib` SHA-256 `9ed0fed7…`, el mismo que [`models/`](../../models/) de este repo |
| Entorno | `xgboost-cpu==3.2.0`, `scikit-learn==1.6.1`, `skforecast==0.24.0` (`dashboard/requirements.txt` y lanzador) |
| Versión versionada | El módulo **se desplegó sin commit** en el repo del PID. Su versión versionada es la de [`app/`](../../app/) en este repo (misma interfaz; `inferencia.py` es una capa fina sobre `src/pm25/`). La copia exacta, sin modificar, está en [`prototipo_desplegado_20261024/`](prototipo_desplegado_20261024/), con sus 12 pruebas en [`tests/test_prototipo.py`](../../tests/test_prototipo.py) |
| Fuente de esta evidencia | `estado_git_pid_servidor.txt` y `fechas_modificacion_servidor.txt`, relevados en el servidor y entregados por César Carballo (2026-12-02) |
| Logs del servicio y captura | TODO: logs de Streamlit del servidor, si se conservan; la captura es la Figura 6 del informe |

## Verificación final (job 142): detalle

- **Cómo se corrió:** se copió `verificacion_final_pm25.py` a `/app/train/` y se lanzó con `submit_cpu`
  (instrucciones: [`documentacion/instrucciones_servidor.md`](../../documentacion/instrucciones_servidor.md)).
- **Qué verifica:** el modelo guardado (`models/modelo_final.joblib`, SHA-256 `9ed0fed7…`) sin reentrenar:
  toda la suite de `pytest` y `scripts/verificar_resultados.py`.
- **Entorno:** imagen `tensorflow_ngc_24.04_tf2_py3_mlcv.sif` (Python 3.10.12), con scikit-learn 1.6.1,
  skforecast 0.24.0 y xgboost-cpu 3.2.0 instalados en `/work/train/.libs_pm25` (ver `pip_freeze.txt`).
  pandas 2.3.3 y numpy 2.2.6.
- **Resultado:** ver `run_info.txt` (`resultado=OK`), `pytest.txt`, `junit.xml`, `verificar_resultados.txt`
  y `verificacion.json` en [`20261202_181202/`](20261202_181202/).
- **Avisos en el log, sin efecto sobre el resultado:**
  - pip avisa de conflictos con paquetes de la imagen (`cudf`, `cupy`, `tensorflow`, `dask-cuda`, `mdit-py-plugins`), que piden
    numpy 1.x o pandas 1.x. Los paquetes del job están en una carpeta aparte y no modifican los de la imagen: esos paquetes piden numpy 1.x, y el job usa numpy 2.2.6 solo dentro de su propia carpeta.
  - Python muestra `AttributeError: _ARRAY_API not found` al importar `pyarrow` (el de la imagen, compilado con NumPy 1.x)
    desde pandas. El aviso no impidió que las pruebas y la verificación terminaran bien (`resultado=OK`). Las corridas siguientes instalan un `pyarrow` compatible
    con NumPy 2 (`pyarrow>=16`) en la carpeta del job para evitar el aviso. Esa mejora se probó en local; **falta confirmarla en el servidor** (Python 3.10) en la próxima corrida.
  - xgboost avisa que la versión (3.2.0) difiere de la del entrenamiento (3.4.1), como se esperaba.
- **Primer intento (job 141):** falló por permisos al crear `/work/train/.repo_pm25`. Las corridas siguientes
  guardan el código y los paquetes en `/outputs/` (ver `instrucciones_servidor.md`).
