# Registro de experimentos

Una fila por experimento relevante. Todas las cifras salen de los outputs guardados en los
notebooks o de los archivos de `experiments/servidor/` y `results/`.

- **Fecha:** cuándo el resultado entró al repo (commit). Los notebooks no guardan la fecha en
  que se ejecutaron.
- **Unidades:** µg/m³.
- **Casos comunes:** horas con valor real (no interpolado) y con predicción en todos los modelos
  comparados.

**Protocolo del desarrollo (notebooks 03, 04 y 06):** Curva de Maroñas; se entrena con 2024 y se
evalúa en 2025 con backtesting (`steps=24`, `refit=False`, `fold_stride=7`), semilla 42. En 04 y 06
se exige la ventana de 168 h completa: 25.563 casos comunes de 30.006.

## Experimentos

| # | Fecha | Notebook / script | Configuración | Datos | Métrica | Resultado | Decisión |
|---|---|---|---|---|---|---|---|
| E0 | 2026-09-20 | Servidor UTEC, Slurm job 122, run `20260920_170006` ([detalle](servidor/20260920_170006/)) | SGD, rezagos 1, 2, 3, 24 y 48; semilla **2026** | Curva de Maroñas (temporal) y Museo Romántico (espacial), 2026 | MAE / RMSE | Temporal: SGD 9,387 / 16,28 vs. persistencia 9,307 / 19,986 (n = 83.124). Espacial: SGD 7,596 / 12,233 vs. persistencia 6,208 / 15,373 (n = 81.372). | Línea base del Entregable 2. **Histórico:** no es el modelo final y usa otra semilla y otros criterios. |
| E1 | 2026-10-20 | `03_modelos_base` | Persistencia estacional; lineal recursivo y directo, rezagos 1, 2, 3, 24 y 48 | Desarrollo, 27.216 casos comunes | MAE / RMSE | Persistencia 11,25 / 25,70; lineal recursivo 10,19 / 19,92; lineal directo 10,51 / 20,27 | Cifras preliminares: el informe usa las del 04 (casos con ventana de 168 h). |
| E2 | 2026-10-20 | `04_seleccion_univariante` §5 | Líneas base con la máscara de 168 h | Desarrollo, 25.563 casos | MAE / RMSE | Persistencia 11,02 / 25,18; lineal recursivo 9,96 / 19,55; lineal directo 10,30 / 19,88 | Referencia para el resto del 04. |
| E3 | 2026-10-20 | `04_seleccion_univariante` §6 | 7 conjuntos de rezagos × {lineal, RF, XGB} (hiperparámetros por defecto), recursiva | Desarrollo | RMSE (MAE) | Mejor lineal: 1–24, 48 y 168 → 9,37 / 19,15. RF: 1–3, 24 y 48 → 10,82 / 21,20. XGB: 1–24 y 48 → 10,49 / 21,02 | Rezagos 1–24, 48 y 168 para el lineal; RF y XGB, provisorios. |
| E4 | 2026-10-20 | `04_seleccion_univariante` §7 | Recursiva vs. directa | Desarrollo | MAE / RMSE | Lineal 9,37 vs. 9,60; RF 10,82 vs. 11,30; XGB 10,49 vs. 11,17 (MAE; recursiva vs. directa) | Se adopta la estrategia recursiva. |
| E5 | 2026-10-20 | `04_seleccion_univariante` §8 | Grilla RF (12) y XGB (8) | Desarrollo | RMSE | RF max_depth = 5, max_features = 0,5 → 9,18 / 19,79. XGB lr = 0,03, max_depth = 5 → 9,82 / 20,41 | Los mejores quedaron en el borde: se amplía la grilla. |
| E6 | 2026-10-20 | `04_seleccion_univariante` §8.1 | Grilla ampliada RF (20) y XGB (8) | Desarrollo | RMSE | RF max_depth = 4, max_features = 0,3 → 8,92 / 19,53. XGB lr = 0,01, max_depth = 7, n = 300 → 19,60 | Hiperparámetros de RF y XGB fijados. |
| E7 | 2026-10-20 | `04_seleccion_univariante` §8.2 | Revisión de rezagos con los modelos ajustados | Desarrollo | RMSE | XGB: 1–24, 48 y 168 → 9,60 / 19,37. RF mantiene 1–3, 24 y 48 (8,92 / 19,53) | XGB pasa a rezagos 1–24, 48 y 168. |
| E8 | 2026-10-20 | `04_seleccion_univariante` §9 | Calendario: hora / + día de la semana y mes / + día del mes | Desarrollo | RMSE | Con la hora: lineal 18,96, RF 19,23, XGB 19,06. El resto no mejora de forma consistente. | Solo la hora del día. |
| E9 | 2026-10-20 | `04_seleccion_univariante` §10 | Comparación univariante final | Desarrollo | MAE / RMSE | Lineal 9,37 / 19,15; RF 8,92 / 19,53; XGB 9,60 / 19,37; + hora: 9,43 / 18,96; 8,79 / 19,23; 9,72 / 19,06 | Pasan los tres al 06 con la hora. |
| E10 | 2026-10-20 | `06_modelos_multivariantes` §5 | + meteorología incremental (viento; + temperatura y humedad; todas) | Desarrollo, 25.563 casos | MAE / RMSE | Con todas: lineal 9,69 / 18,11; RF 7,95 / 17,91; **XGB 7,98 / 16,99** (−32,5 % de RMSE vs. persistencia) | XGBoost con todas las variables: menor RMSE. |
| E11 | 2026-10-20 | `06_modelos_multivariantes` §8 | Ablación en XGB (quitar una variable o grupo) | Desarrollo | Δ RMSE | hora +0,99; velocidad +0,27; visibilidad +0,22; temperatura +0,13; u/v −0,01; humedad −0,08. Sin humedad y sin u/v a la vez: 17,02 (vs. 16,99). | Se mantienen las 6 variables meteorológicas. |
| E12 | 2026-10-20 | `06_modelos_multivariantes` §9 | Grilla XGB con meteorología (8 combinaciones) | Desarrollo | RMSE | lr = 0,01, max_depth = 7, n = 300 sigue siendo la mejor (16,99) | Se congela `configs/modelo_final.json`. |
| E13 | 2026-12-02 | `07_evaluacion_final` | Configuración congelada; entrenamiento con todo 2024–2025; sin reentrenar | Curva de Maroñas ene–may 2026 (temporal), 78.840 casos | MAE / RMSE | **XGB 6,84 / 13,72**; lineal + hora 8,29 / 15,77; persistencia 9,31 / 20,34 | Resultado final (validación temporal). |
| E14 | 2026-12-02 | `07_evaluacion_final` | Ídem, mismo modelo | Museo Romántico ene–may 2026 (espacial), 74.094 casos | MAE / RMSE | **XGB 5,66 / 10,49**; lineal + hora 6,56 / 12,25; persistencia 6,35 / 15,98 | Resultado final (validación espacial). |
| E15 | 2026-12-02 | `08_prueba_sensibilidad` | Misma configuración, serie **sin** top-coding (valores crudos) | Las dos estaciones, 2026 | MAE / RMSE | XGB crudo: Curva 6,91 / 13,91; Museo 5,73 / 10,55 (vs. 6,84 / 13,72 y 5,66 / 10,49 con top-coding). Cambian 11 horas de la serie. | Prueba de robustez: las conclusiones no dependen del top-coding. No cambia el modelo final. |
| E16 | 2026-12-02 | `scripts/verificar_resultados.py` (local) | Modelo guardado `models/modelo_final.joblib`, sin reentrenar | Las dos estaciones, 2026 | MAE / RMSE | Reproduce E13 y E14 dentro de ±0,01, con los mismos casos comunes. Predicciones idénticas a las guardadas (máx. 1,4e-14). | El artefacto guardado es el de la evaluación final. |
| E17 | TODO | `scripts/servidor/verificacion_final.sbatch` (servidor UTEC) | Ídem E16 + `pytest` | Ídem | Ídem | TODO: completar con `experiments/servidor/<fecha_hora>/` | Evidencia del servidor para la entrega final. |
