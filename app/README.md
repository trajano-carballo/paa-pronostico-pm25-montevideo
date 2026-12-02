# Prototipo: módulo «Pronóstico PM2,5»

Es el módulo que corre en el servidor de UTEC dentro del dashboard del Proyecto de Ingeniería de
Datos (PID). Se desplegó el 23 y 24/10/2026 **sin commit** en el repo del PID; **esta carpeta es su
versión versionada**. Detalle y evidencias:
[`experiments/servidor/README.md`](../experiments/servidor/README.md#prototipo-desplegado-en-el-servidor).

## Cómo correrlo (sin reentrenar)

```powershell
# Usuario Estándar (PowerShell, desde la raíz del repo, con el entorno instalado)
.venv\Scripts\streamlit run app/app.py
```

Se abre en <http://localhost:8501>. Elegís estación, fecha y hora (enero a mayo de 2026) y
muestra el pronóstico de las 24 horas siguientes junto con lo medido. No necesita PostgreSQL ni
MongoDB: lee `models/`, `configs/` y `data/processed/` del repo.

## Archivos

| Archivo | Origen | Cambios respecto del servidor |
|---|---|---|
| `pronostico/inferencia.py` | Servidor UTEC, `/app/proyecto-bdd/pronostico/` (24/10/2026) | Pasó a ser una **capa fina sobre `src/pm25/`**, la fuente única del pipeline, con la misma interfaz (mismas funciones, argumentos y salidas; los errores de entrada siguen siendo `EntradaInvalida`). Se verificó que da salidas idénticas en todos los orígenes. La copia exacta de lo desplegado está en [`experiments/servidor/prototipo_desplegado_20261024/`](../experiments/servidor/prototipo_desplegado_20261024/). |
| `pronostico/vista.py` | Ídem | Ninguno |
| `pronostico/__init__.py` | Ídem | Ninguno |
| `app.py` | Nuevo | Arranque mínimo: configura la página y llama a `mostrar_pronostico()`. En el servidor, eso lo hace `dashboard/app.py` del PID. |

Las 12 pruebas originales del módulo están en [`tests/test_prototipo.py`](../tests/test_prototipo.py).

## Qué hace (informe, sección 4.2)

- carga el modelo final ya entrenado (`models/modelo_final.joblib`, el mismo archivo que usa el servidor), sin volver a entrenarlo;
- toma las 168 horas de PM2.5 anteriores y la meteorología de las 24 horas siguientes, y pronostica de t+1 a t+24;
- muestra el pronóstico junto con lo medido y ubica el promedio de 24 h respecto del objetivo de
  25 µg/m³ del Decreto 135/021 (tolerancia 38 µg/m³), con la guía de la OMS (15 µg/m³) como referencia;
- explica en lenguaje no técnico la normativa, qué tan confiable es el pronóstico y sus límites.

Solo ofrece momentos con la ventana y la meteorología completas: 3.289 en Curva de Maroñas y
3.111 en Museo Romántico.

## Verificación (2026-12-02, local)

- 12 de 12 pruebas originales pasan, con xgboost 3.4.1 y con xgboost-cpu 3.2.0.
- Con `streamlit.testing` (AppTest), el módulo responde sin errores con una fecha de cada estación:
  - Curva de Maroñas, 10/03/2026 08:00: promedio pronosticado 10,0 µg/m³ y medido 12,5 µg/m³;
  - Museo Romántico, 02/04/2026 08:00: promedio pronosticado 17,4 µg/m³ y medido 10,2 µg/m³.
- `streamlit run app/app.py` levanta y responde (health `ok`).
- Después de pasar `inferencia.py` a capa fina, las salidas, los resúmenes y los orígenes son idénticos a los
  del módulo desplegado en los 3.289 + 3.111 orígenes, y `verificar_resultados.py` sigue dando todo igual.

**Aviso conocido:** Streamlit 1.68 avisa que `use_container_width` (usado en `vista.py`) está
deprecado. Funciona igual. No se cambió `vista.py`, para que siga siendo la copia de lo desplegado.

## Versiones

| Dónde | xgboost | scikit-learn | skforecast |
|---|---|---|---|
| Servidor de UTEC (dashboard) | xgboost-cpu 3.2.0 | 1.6.1 | 0.24.0 |
| Local / `requirements.txt` (las del entrenamiento) | 3.4.1 | 1.6.1 | 0.24.0 |

`inferencia.py` exige scikit-learn y skforecast exactos; con xgboost solo avisa si la versión
difiere. Con las dos versiones de xgboost, las predicciones son idénticas.

## Qué viene del PID y qué es nuevo del PAA

| Componente | Origen |
|---|---|
| Dashboard base (Streamlit), warehouse y ETL de PM2.5 y meteorología | PID: <https://git.utec.edu.uy/santiago.paulo/proyecto-bdd.git> |
| Módulo «Pronóstico PM2,5», modelo final, pipeline de inferencia (`src/pm25/`) y pruebas | Nuevo en el PAA |
