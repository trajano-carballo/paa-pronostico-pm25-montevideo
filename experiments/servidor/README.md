# Evidencias del servidor institucional (UTEC)

La guía (apartado 4.2) pide usar el servidor en cada entrega técnica, con logs que permitan
identificar la fecha, el usuario, la tarea y el resultado, y relacionarlos con scripts,
configuraciones y artefactos. Cada corrida tiene su carpeta `<fecha_hora>/`.

| Corrida | Fecha | Responsable | Tarea | Script / configuración | Resultado | Estado |
|---|---|---|---|---|---|---|
| [`20260920_170006`](20260920_170006/) | 2026-09-20 | TODO: completar quién la lanzó | Línea base del **Entregable 2**: SGD con rezagos 1, 2, 3, 24 y 48, semilla 2026, horizonte 24 (Slurm job 122, `grp01_cpu_train_modelo_base_pm25`) | El script de esa corrida no está en el repo (TODO). Parámetros en `run_info.txt`. | Temporal: SGD MAE 9,387 / RMSE 16,28 vs. persistencia 9,307 / 19,986. Espacial: SGD 7,596 / 12,233 vs. persistencia 6,208 / 15,373. | **Histórico.** Se conserva como evidencia del E2. No es el modelo final: usa otro modelo, otra semilla y criterios de preprocesamiento anteriores. No se actualiza. |
| TODO `<fecha_hora>` | TODO | TODO | **Verificación final:** `pytest` + `scripts/verificar_resultados.py` desde `models/modelo_final.joblib`, sin reentrenar | [`scripts/servidor/verificacion_final.sbatch`](../../scripts/servidor/verificacion_final.sbatch), `configs/modelo_final.json` | TODO | Pendiente de correr. Instrucciones: [`documentacion/instrucciones_servidor.md`](../../documentacion/instrucciones_servidor.md) |

## Prototipo alojado en el servidor

El módulo «Pronóstico PM2,5» corre dentro del dashboard del Proyecto de Ingeniería de Datos (PID),
hecho con Streamlit y alojado en el servidor de UTEC (informe, sección 4.2 y Figura 6). Usa el
modelo final ya entrenado, sin volver a entrenarlo.

| Dato | Valor |
|---|---|
| Commit desplegado (repo del PID) | TODO |
| Commit de este repo del que salen el modelo y el pipeline | TODO |
| Fecha de despliegue | TODO |
| Responsable | TODO |
| Dirección del dashboard (si se puede compartir) | TODO |
| Logs del servicio (fecha, usuario, inicio del servicio, consultas de ejemplo) | TODO: agregar en `experiments/servidor/dashboard/` |
| Captura del módulo funcionando | TODO (la Figura 6 del informe) |
