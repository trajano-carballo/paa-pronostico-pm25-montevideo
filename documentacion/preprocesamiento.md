# Preprocesamiento (criterio final)

Este documento resume cómo se pasa de los datos originales de `data/raw/` a las series
horarias de `data/processed/`. Todo sale de los notebooks
[`01_preprocesamiento.ipynb`](../notebooks/01_preprocesamiento.ipynb) (PM2.5) y
[`05_preprocesamiento_exogenas.ipynb`](../notebooks/05_preprocesamiento_exogenas.ipynb)
(meteorología). Las cifras son las de sus outputs.

El criterio anterior (outliers de validez y contextuales) quedó como histórico en
[`historico/preprocesamiento_pipeline_anterior.md`](historico/preprocesamiento_pipeline_anterior.md).

## PM2.5 (notebook 01)

**Entrada:** `data/raw/pm25_original.csv.gz`, datos por minuto (1.314.267 filas).
Curva de Maroñas mide cada 1 min y Museo Romántico cada ~2 min. Los timestamps se pasan a
`America/Montevideo` (UTC−3). El archivo original no se modifica: se trabaja sobre una copia.

| Paso | Qué se hace | Resultado |
|---|---|---|
| 1. Diagnóstico | Faltantes explícitos (valor vacío o marcado) e implícitos (saltos > 90 s en Curva, > 5 min en Museo). | Curva: 35 episodios explícitos (30.742 registros) y 994 huecos implícitos. Museo: 7 episodios (57 registros) y 1.325 huecos. |
| 2. Top-coding | Los valores minutales mayores a **1000 µg/m³** pasan a 1000. No se eliminan valores extremos con IQR ni con otro criterio estadístico. | 41 minutos recortados, todos en Curva (máximo original 3968). |
| 3. Agregación horaria | Promedio por hora, sin imputar minutos. Una hora es válida si tiene **≥ 75 %** de los registros esperados: 45 de 60 (Curva) y 23 de 30 (Museo). Fuente: Guía DCA 04 del Ministerio de Ambiente. Se completa la grilla horaria. | Curva: 19.773 horas válidas de 21.024. Museo: 3.451 de 3.480. |
| 4. Partición | Desarrollo: 2024-01-01 a 2025-12-31 (solo Curva). Test: 2026-01-01 a 2026-05-25 (las dos estaciones). El test no se usa para ninguna decisión. | — |
| 5. Faltantes horarios | **Interpolación lineal de huecos de hasta 3 h**, por separado en cada partición y solo entre dos valores reales. Los huecos más largos quedan como NaN. No se borran filas, para que el rezago `k` siga siendo "hace k horas". | Interpoladas: 25 (Curva, desarrollo), 4 (Curva, test) y 18 (Museo, test). |

**Por qué top-coding y no descarte.** La Unidad de Calidad de Aire de la Intendencia
confirmó que los episodios altos consultados no eran datos inválidos. Además, cerca de
Curva de Maroñas hay quema de residuos y el monitor (Aeroqual AQM65) registra picos rápidos.
Pero el sensor no está calibrado por encima de 1000 µg/m³, así que esos valores se limitan:
se conserva la señal de que hubo un episodio fuerte sin dar por exacta su magnitud.
El notebook 08 muestra que usar los valores crudos cambia poco las métricas (11 horas distintas).

**Por qué lineal y 3 h.** En un benchmark con huecos artificiales de 1 a 4 h, la
interpolación lineal tuvo menor MAE que la cuadrática y que la media del contexto
(3,36 / 4,12 / 4,83 / 5,50 µg/m³). El límite de 3 h sigue a Karimian et al. (2019).

**Salida:** `data/processed/pm25_horario_preprocesado.csv`, con estas columnas:
- `pm25`: valor real (NaN si la hora no es válida). Las métricas se calculan solo sobre esta columna.
- `pm25_modelo`: entrada del modelo, con los huecos de hasta 3 h interpolados.
- `interpolada`, `valida`, `n_validos`, `n_recortados`, `particion`.

## Meteorología SUMU (notebook 05)

**Entrada:** `data/raw/meteorologia_original.csv`, METAR horario del Aeropuerto de Carrasco.

| Paso | Qué se hace | Resultado |
|---|---|---|
| 1. Diagnóstico | Horas sin registro y filas marcadas como no utilizables. | 47 horas sin registro; 10 filas marcadas. |
| 2. Rangos físicos | Rangos fijados de antemano: temperatura −10 a 45 °C, humedad 0–100 %, dirección 0–360°, velocidad 0–60 nudos, visibilidad 0–10 km. Lo que queda fuera pasa a NaN. No se eliminan valores por criterios estadísticos. | 1 caso: viento de 162 nudos el 20/12/2025 a las 12:00. |
| 3. Transformaciones | Nudos → m/s y millas → km. La dirección se reemplaza por las componentes `viento_u` y `viento_v` (velocidad × seno/coseno); en calma, las dos valen 0. | Variables: `temperatura`, `humedad`, `velocidad_viento_ms`, `viento_u`, `viento_v`, `visibilidad_km`. |
| 4. Faltantes | El mismo criterio que PM2.5: interpolación lineal de huecos de hasta 3 h por partición. | 47–48 valores interpolados por variable; quedan 10 horas con NaN en desarrollo y 0 en test. |

**Salida:** `data/processed/meteorologia_horaria_preprocesada.csv`. Todas las horas de
PM2.5 de las dos estaciones tienen su fila meteorológica.

## Cómo lo usa el modelo

El modelo final (`configs/modelo_final.json`) usa `pm25_modelo` con rezagos 1–24, 48 y 168,
la hora del día y las 6 variables meteorológicas. `skforecast` descarta las ventanas de
entrenamiento que tienen NaN. En inferencia, el pipeline de `src/pm25/` exige la ventana
de 168 h y las exógenas de las 24 h siguientes sin NaN, después de aplicar este mismo
preprocesamiento.
