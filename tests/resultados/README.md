# Registro de pruebas del pipeline de inferencia

Pruebas de `src/pm25/` (guía, apartado 4.5). Se corren desde la raíz del repo:

```powershell
# Usuario Estándar
.venv\Scripts\python -m pytest -v
```

| Ejecución | Entorno | Commit | Resultado | Archivos |
|---|---|---|---|---|
| 2026-12-02 15:57 | Windows 11 local, Python 3.13.7, skforecast 0.24.0, scikit-learn 1.6.1, xgboost 3.4.1 | `8a12cb9` | 35 de 35 pasan | [`pytest_20261202.txt`](pytest_20261202.txt), [`junit_20261202.xml`](junit_20261202.xml) |
| TODO | Servidor UTEC (job `scripts/servidor/verificacion_final.sbatch`) | TODO | TODO | `experiments/servidor/<fecha_hora>/` |

> **TODO:** faltan los 12 tests originales del módulo «Pronóstico PM2,5» del dashboard. Llegan con el
> código del módulo. Cuando lleguen, se suman sin repetir los casos que ya están acá.

## Qué verifica cada prueba

| Prueba | Qué verifica | Resultado | Error detectado | Corrección |
|---|---|---|---|---|
| `test_artefactos::test_configuracion_congelada` | `configs/modelo_final.json`: rezagos 1–24, 48 y 168; 24 pasos; semilla 42; orden de las exógenas | Pasa | — | — |
| `test_artefactos::test_configuracion_incompleta_falla` | Una configuración sin claves obligatorias se rechaza | Pasa | — | — |
| `test_artefactos::test_hashes_de_metadata_coinciden` | SHA-256 del modelo, la configuración, los CSV de entrada y los resultados = `models/metadata.json` | Pasa | Durante el desarrollo, en Windows los CSV y JSON se convertían a CRLF al hacer checkout y el hash no coincidía con el de Linux | `.gitattributes`: datos y JSON sin conversión de fin de línea |
| `test_artefactos::test_metadata_respeta_modelo_final_info` | `metadata.json` incluye sin cambios `modelo_final_info.json` | Pasa | — | — |
| `test_artefactos::test_modelo_cargado_coincide_con_la_configuracion` | El joblib es un `ForecasterRecursive` con `XGBRegressor` ajustado, con los rezagos, la ventana (168), las exógenas y los hiperparámetros de la configuración | Pasa | Durante el desarrollo, la carga en Windows fallaba con `XGBoostError: input stream corrupted`. Causa: XGBoost guarda el estado de su generador aleatorio en un formato que depende de la plataforma, y el modelo se guardó en Linux (Colab). | `src/pm25/modelo.py` adapta ese campo en memoria solo si la carga normal falla. No cambia el archivo ni las predicciones, como verifican las pruebas integrales. |
| `test_artefactos::test_modelo_inexistente_falla` | Ruta de modelo inexistente: error claro | Pasa | — | — |
| `test_artefactos::test_modelo_con_hash_distinto_falla` | Si el SHA-256 no coincide con `metadata.json`, el modelo no se carga | Pasa | — | — |
| `test_entrada::test_entrada_valida_tiene_el_esquema_esperado` | Ventana de 168 h que termina en el origen; exógenas `hora` + 6 meteorológicas para las 24 h siguientes | Pasa | — | — |
| `test_entrada::test_estacion_desconocida` | Estación fuera de las dos del proyecto (p. ej. Tres Cruces) | Pasa | — | — |
| `test_entrada::test_fecha_fuera_de_rango` (3 casos) | Origen en el período de desarrollo, sin 24 h por delante o en 2027 | Pasa | — | — |
| `test_entrada::test_museo_necesita_168_h_de_historia` | Museo Romántico: primer origen 2026-01-07 23:00, porque antes no hay 168 h de historia | Pasa | — | — |
| `test_entrada::test_fecha_mal_formada` (2 casos) | Texto que no es fecha; hora que no es en punto | Pasa | — | — |
| `test_entrada::test_fecha_sin_zona_horaria_se_toma_como_montevideo` | Una fecha sin zona horaria se interpreta en America/Montevideo | Pasa | — | — |
| `test_entrada::test_nan_en_la_ventana` | NaN en la ventana de PM2.5 | Pasa | — | — |
| `test_entrada::test_origen_real_con_hueco_en_la_ventana_se_rechaza` | Origen real de Museo Romántico con una hora sin dato en su ventana | Pasa | — | — |
| `test_entrada::test_ventana_corta` | Ventana de 167 h | Pasa | — | — |
| `test_entrada::test_ventana_no_consecutiva` | 168 valores pero con una hora salteada | Pasa | — | — |
| `test_entrada::test_ventana_sin_zona_horaria` | Índice de fechas sin zona horaria | Pasa | — | — |
| `test_entrada::test_columna_exogena_faltante` (4 casos) | Falta `hora`, `temperatura`, `viento_u` o `visibilidad_km` | Pasa | — | — |
| `test_entrada::test_nan_en_exogenas` | NaN en la meteorología de las 24 h a pronosticar | Pasa | — | — |
| `test_entrada::test_exogenas_con_horizonte_incompleto` | Exógenas de solo 23 h | Pasa | — | — |
| `test_entrada::test_hora_del_dia_inconsistente` | La columna `hora` no coincide con el índice | Pasa | — | — |
| `test_entrada::test_csv_sin_columnas_obligatorias` | CSV de PM2.5 sin `pm25_modelo` | Pasa | — | — |
| `test_pronostico::test_origenes_disponibles_como_en_el_informe` | 3.289 orígenes disponibles en Curva de Maroñas y 3.111 en Museo Romántico (informe, sección 4.2) | Pasa | — | — |
| `test_pronostico::test_formato_tipo_y_rango_de_la_salida` (2 estaciones) | 24 valores `float64` finitos, no negativos y por debajo de 1000; `h` = 1..24; índice horario desde origen + 1 h, en America/Montevideo | Pasa | — | — |
| `test_pronostico::test_integral_reproduce_la_evaluacion_final` (2 estaciones) | De las series preprocesadas a la predicción, en 20 orígenes al azar (semilla 42): igual a `results/predicciones_test_2026.csv.gz` (tolerancia 1e-6) | Pasa | — | — |
| `test_pronostico::test_pronostico_es_determinista` | Dos llamadas iguales dan el mismo resultado | Pasa | — | — |

## Verificación de la evaluación final

`scripts/verificar_resultados.py` no es un test de pytest: vuelve a pronosticar **todos** los
orígenes del período de prueba con el modelo guardado y recalcula las métricas del informe.
Corrida local del 2026-12-02: todo coincide. Los casos comunes son 78.840 (Curva de Maroñas)
y 74.094 (Museo Romántico), las 12 métricas están dentro de la tolerancia 0,01, y la mayor
diferencia con las predicciones guardadas es 1,4e-14. La salida está en el README principal.
