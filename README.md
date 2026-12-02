# Pronóstico horario de PM2.5 en Montevideo (t+1 a t+24)

Proyecto de Aprendizaje Automático (PAA), UTEC, Licenciatura en Ingeniería de Datos e
Inteligencia Artificial, 2026.

- **Equipo:** César Carballo, Gael Paulo y Bruno del Valle.
- **Tutor:** Pablo Cuña.
- **Informe final:** [`documentacion/informe_final.pdf`](documentacion/informe_final.pdf) ([.docx](documentacion/informe_final.docx)).
- **Versión de entrega:** tag [`v1.0-entrega-final`](https://github.com/trajano-carballo/paa-pronostico-pm25-montevideo/tree/v1.0-entrega-final) (TODO: se crea después de los commits de los tres integrantes).

## Qué hace

Pronostica la concentración de PM2.5 de cada una de las **24 horas siguientes**, con datos de
la red de calidad del aire de la Intendencia de Montevideo y la meteorología del Aeropuerto de
Carrasco (SUMU).

El **modelo final** es un XGBoost con estrategia recursiva. Usa:
- rezagos de 1 a 24, 48 y 168 horas;
- la hora del día;
- 6 variables meteorológicas: temperatura, humedad, velocidad del viento, componentes u y v del viento y visibilidad.

Se entrena **una sola vez** con Curva de Maroñas 2024–2025. Después se evalúa **sin reentrenar**
en enero–mayo de 2026, de dos formas:
- **temporal:** en la misma estación, Curva de Maroñas;
- **espacial:** en otra estación, Museo Romántico.

La configuración congelada está en [`configs/modelo_final.json`](configs/modelo_final.json).

### Origen en el Proyecto de Ingeniería de Datos (PID)

Este proyecto parte del PID del mismo equipo. Repo del PID:
<https://git.utec.edu.uy/santiago.paulo/proyecto-bdd.git>. Este repo se puede usar solo: trae los
datos ya exportados y no necesita el warehouse ni el código del PID.

| Componente | Viene de | En este repo |
|---|---|---|
| Warehouse, ETL de PM2.5 y METAR, export de datos crudos | PID | Los CSV exportados (`data/raw/`), su reporte y una copia de `etl/download.py` en [`scripts/pid/`](scripts/pid/README.md). Los datos de 2026 se cargaron en el warehouse del PID en un entorno local del equipo y desde ahí se exportó `data/raw/`; el script de exportación no se conserva en este repo. |
| Dashboard base (Streamlit) alojado en el servidor de UTEC, con PostgreSQL y MongoDB | PID | No. El dashboard sigue en el PID. Solo se describe cómo integra el módulo de pronóstico. |
| Preprocesamiento para el modelo (top-coding, horas válidas, interpolación) | **Nuevo en el PAA** | `notebooks/01`, `notebooks/05`, `data/processed/` |
| Selección de modelos, evaluación final y prueba de sensibilidad | **Nuevo en el PAA** | `notebooks/03` a `notebooks/08` |
| Modelo final entrenado y metadatos | **Nuevo en el PAA** | `models/` |
| Pipeline de inferencia | **Nuevo en el PAA** | `src/pm25/` |
| Módulo «Pronóstico PM2,5»: se integró al dashboard del PID el 23-24/10/2026 sin commit en ese repo | **Nuevo en el PAA** | `app/` es su versión versionada; corre sola con `streamlit run app/app.py` |

## Estructura

```text
README.md                 este archivo
CONTRIBUCIONES.md         qué hizo cada integrante
registro_uso_IA.md        registro de uso de IA generativa
requirements.txt          dependencias con versiones fijadas
configs/                  configuración congelada del modelo final
data/raw/                 datos originales (PM2.5 por minuto y METAR horario)  -> ver data/README.md
data/processed/           series horarias preprocesadas (salida de los notebooks 01 y 05)
notebooks/                01 a 08, con sus outputs (evidencia de cada resultado)
src/pm25/                 pipeline de inferencia: validar, armar la entrada y pronosticar
models/                   modelo entrenado (.joblib), su ficha y metadata.json (versiones y SHA-256)
app/                      prototipo: módulo «Pronóstico PM2,5» (copia del desplegado en el servidor)
tests/                    pruebas del pipeline; tests/resultados/ guarda las ejecuciones
results/                  predicciones de 2026 y tablas de la prueba de sensibilidad
scripts/                  verificar_resultados.py, generar_metadata.py, job del servidor y scripts del PID
experiments/              registro de experimentos y evidencias del servidor de UTEC
documentacion/            informe, preprocesamiento, trabajos relacionados, instrucciones, histórico
```

## Datos

- **PM2.5:** Intendencia de Montevideo, red de monitoreo de calidad del aire (datos abiertos).
- **Meteorología:** METAR de SUMU, del Iowa Environmental Mesonet.
- **Licencia de los datos:** TODO, ver [`data/README.md`](data/README.md).
- Los datos ya están en el repo: al clonarlo quedan disponibles.
- Fuentes, archivos y SHA-256: [`data/README.md`](data/README.md) y [`models/metadata.json`](models/metadata.json).
- Criterio de preprocesamiento: [`documentacion/preprocesamiento.md`](documentacion/preprocesamiento.md).

## Instalación

Requiere **Python 3.12 o superior**, porque xgboost 3.4.1 lo exige. Probado con Python 3.13.7 en
Windows 11.

| Dónde | xgboost | scikit-learn | skforecast |
|---|---|---|---|
| Local (`requirements.txt`, las versiones del entrenamiento) | 3.4.1 | 1.6.1 | 0.24.0 |
| Servidor de UTEC (dashboard y job de verificación, Python 3.10) | xgboost-cpu 3.2.0 | 1.6.1 | 0.24.0 |

Con xgboost 3.2.0 el código solo avisa que la versión difiere. Se verificó que las predicciones
son idénticas con las dos versiones (`tests/resultados/README.md`).

```powershell
# Usuario Estándar (PowerShell, Windows)
git clone https://github.com/trajano-carballo/paa-pronostico-pm25-montevideo.git
cd paa-pronostico-pm25-montevideo
python -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt
```

```bash
# Usuario Estándar (Linux / macOS)
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

## Ejecución

### Verificar los resultados sin reentrenar (recomendado)

```powershell
# Usuario Estándar
.venv\Scripts\python scripts\verificar_resultados.py
```

Carga `models/modelo_final.joblib` (el que usa el prototipo desplegado, entrenado el 2026-10-23 en
Colab con el notebook 07), vuelve a pronosticar todo el período de prueba (unos 5 min)
y compara con el informe. Salida obtenida el 2026-12-02 (Windows 11, local):

```text
== Curva de Maroñas ==  orígenes: 3289  (138.1 s)
Casos comunes: 78840 (esperado 78840) OK
                 modelo métrica  calculado  informe  diferencia resultado
    XGB + meteo (final)     MAE     6.8438     6.84      0.0038        OK
    XGB + meteo (final)    RMSE    13.7217    13.72      0.0017        OK
          Lineal + hora     MAE     8.2887     8.29     -0.0013        OK
          Lineal + hora    RMSE    15.7686    15.77     -0.0014        OK
Persistencia estacional     MAE     9.3125     9.31      0.0025        OK
Persistencia estacional    RMSE    20.3420    20.34      0.0020        OK
Predicciones XGBoost vs. results/: máx. |dif| = 1.42e-14; mismos casos comunes: True -> OK

== Museo Romántico ==  orígenes: 3111  (145.8 s)
Casos comunes: 74094 (esperado 74094) OK
                 modelo métrica  calculado  informe  diferencia resultado
    XGB + meteo (final)     MAE     5.6603     5.66      0.0003        OK
    XGB + meteo (final)    RMSE    10.4925    10.49      0.0025        OK
          Lineal + hora     MAE     6.5583     6.56     -0.0017        OK
          Lineal + hora    RMSE    12.2532    12.25      0.0032        OK
Persistencia estacional     MAE     6.3546     6.35      0.0046        OK
Persistencia estacional    RMSE    15.9829    15.98      0.0029        OK
Predicciones XGBoost vs. results/: máx. |dif| = 1.42e-14; mismos casos comunes: True -> OK

RESULTADO: TODO COINCIDE
```

La línea base lineal no tiene modelo guardado, porque no es el modelo de la entrega. Para no
reentrenarla, el script usa sus predicciones guardadas en `results/`. La persistencia se
recalcula desde la serie.

### Pruebas

```powershell
# Usuario Estándar
.venv\Scripts\python -m pytest -v
```

Son 49 pruebas y tardan menos de 30 s:
- las **12 originales** del módulo desplegado (`tests/test_prototipo.py`), que son las que cita el informe;
- **37 agregadas** en la entrega final para `src/pm25/`.

Qué verifica cada una y las ejecuciones guardadas:
[`tests/resultados/README.md`](tests/resultados/README.md).

### Pronóstico desde Python (sin reentrenar)

```python
import sys; sys.path.insert(0, "src")
from pm25 import Recursos, pronosticar
rec = Recursos.cargar()
print(pronosticar("Museo Romántico", "2026-03-10 08:00", rec))   # 24 filas: h, pm25_pronostico, pm25_real
```

### Prototipo

```powershell
# Usuario Estándar
.venv\Scripts\streamlit run app/app.py
```

Abre el módulo «Pronóstico PM2,5» en <http://localhost:8501>, sin PostgreSQL ni MongoDB y sin
reentrenar. Es la versión versionada del módulo desplegado en el dashboard del servidor de UTEC
(ver [`app/README.md`](app/README.md)).

### Notebooks (en orden)

Se pueden abrir en Google Colab o en local; para local hay que instalar Jupyter aparte
(`pip install notebook`).
- **En Colab:** clonan el repo en el tag de entrega.
- **En local:** usan rutas relativas a la raíz del repo.

Los outputs guardados son la evidencia de los resultados del informe: no hace falta volver a
ejecutarlos.

| Notebook | Qué hace | ¿Entrena modelos? | Tiempo (según los outputs) |
|---|---|---|---|
| `01_preprocesamiento` | PM2.5: diagnóstico, top-coding, agregación horaria, partición y faltantes. Escribe `data/processed/pm25_horario_preprocesado.csv`. | No | No registrado |
| `02_analisis_exploratorio` | Análisis exploratorio | No | No registrado |
| `03_modelos_base` | Líneas base y primeros lineales (cifras preliminares) | Sí (backtesting) | No registrado |
| `04_seleccion_univariante` | Rezagos, estrategia, hiperparámetros y calendario | Sí (backtesting) | ~52 min |
| `05_preprocesamiento_exogenas` | Meteorología. Escribe `data/processed/meteorologia_horaria_preprocesada.csv`. | No | No registrado |
| `06_modelos_multivariantes` | Meteorología, ablación, ajuste y configuración congelada | Sí (backtesting) | ~13 min |
| `07_evaluacion_final` | Evaluación final 2026. Guarda el modelo y las predicciones. | Sí (una vez, con 2024–2025) | ~2 min |
| `08_prueba_sensibilidad` | Misma evaluación con valores crudos (sin top-coding) | Sí (una vez por versión) | ~5 min |

Para usar el modelo **sin reentrenar**, alcanza con `models/` + `src/pm25/`: no hace falta
correr ningún notebook.

## Resultados esperados (informe final)

Las cifras son de enero a mayo de 2026, sin reentrenar, en µg/m³.

| Estación | Validación | Casos comunes | XGBoost final (MAE / RMSE) | Lineal + hora | Persistencia estacional |
|---|---|---|---|---|---|
| Curva de Maroñas | Temporal | 78.840 | **6,84 / 13,72** | 8,29 / 15,77 | 9,31 / 20,34 |
| Museo Romántico | Espacial | 74.094 | **5,66 / 10,49** | 6,56 / 12,25 | 6,35 / 15,98 |

Frente a la persistencia, el XGBoost baja el RMSE un 32,5 % en Curva de Maroñas y un 34,4 % en
Museo Romántico. El detalle de cada experimento está en
[`experiments/registro_experimentos.md`](experiments/registro_experimentos.md).

## Servidor institucional

Las evidencias del servidor de UTEC (con fecha, responsable, script, configuración y resultado)
están en [`experiments/servidor/`](experiments/servidor/README.md). Para lanzar la verificación
final ahí: [`documentacion/instrucciones_servidor.md`](documentacion/instrucciones_servidor.md).

## Más documentación

- Preprocesamiento: [`documentacion/preprocesamiento.md`](documentacion/preprocesamiento.md)
- Trabajos relacionados y referencias: [`documentacion/trabajos_relacionados/referencias.md`](documentacion/trabajos_relacionados/referencias.md)
- Constancia de seguimiento del tutor: TODO (`documentacion/constancia_tutor.pdf`)
- Cómo suma cada integrante su commit: [`documentacion/instrucciones_integrantes.md`](documentacion/instrucciones_integrantes.md)
- Documentos reemplazados: [`documentacion/historico/`](documentacion/historico/)
