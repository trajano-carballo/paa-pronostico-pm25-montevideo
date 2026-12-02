# Prototipo: módulo «Pronóstico PM2,5»

> **TODO:** falta el código del módulo. Hoy vive dentro del dashboard del Proyecto de Ingeniería
> de Datos (PID). César lo está separando del resto del dashboard y llega en una segunda tanda,
> junto con sus 12 pruebas. **No se escribe de cero.** Cuando llegue:
> 1. se copia a esta carpeta como `app/app.py` (más los archivos que necesite);
> 2. se adapta para que use `src/pm25/` y `models/`, sin reentrenar y sin depender del warehouse del PID;
> 3. sus 12 pruebas se suman a `tests/`, sin repetir casos;
> 4. se comprueba que levanta en local y que responde con una fecha de cada estación.

## Qué hace (informe, sección 4.2)

La persona usuaria elige una estación, una fecha y una hora entre enero y mayo de 2026. El módulo:
- carga el modelo final ya entrenado, sin volver a entrenarlo, y las series preprocesadas;
- toma las 168 horas de PM2.5 anteriores y la meteorología de las 24 horas siguientes, y pronostica de t+1 a t+24;
- muestra el pronóstico junto con lo medido y compara el promedio de 24 h con el objetivo de
  25 µg/m³ del Decreto 135/021 (tolerancia de 38 µg/m³), con la guía de la OMS (15 µg/m³) como referencia;
- explica en lenguaje no técnico la normativa, qué tan confiable es el pronóstico y sus límites.

Solo ofrece momentos con la ventana y la meteorología completas: 3.289 en Curva de Maroñas y
3.111 en Museo Romántico.

## Lo que ya está listo para el módulo

El pipeline `src/pm25/` ya resuelve la parte de inferencia:

```python
import sys; sys.path.insert(0, "src")
from pm25 import Recursos, origenes_disponibles, pronosticar, EntradaInvalida

rec = Recursos.cargar()                                  # configuración + modelo + series (una vez)
fechas = origenes_disponibles("Museo Romántico", rec)    # momentos que se pueden elegir
tabla = pronosticar("Museo Romántico", fechas[0], rec)   # 24 filas: h, pm25_pronostico, pm25_real
```

En Streamlit, `Recursos.cargar()` va dentro de una función con `@st.cache_resource`, para cargar
el modelo una sola vez. Si la entrada no sirve, `pronosticar` lanza `EntradaInvalida` con un
mensaje claro para mostrar en pantalla.

## Cómo se va a correr (cuando esté el código)

```powershell
# Usuario Estándar (PowerShell, desde la raíz del repo, con el entorno activado)
streamlit run app/app.py
```

## Qué viene del PID y qué es nuevo del PAA

| Componente | Origen |
|---|---|
| Dashboard base (Streamlit), warehouse y ETL de PM2.5 y meteorología | PID (TODO: enlace al repo del PID) |
| Módulo «Pronóstico PM2,5», modelo final, pipeline de inferencia (`src/pm25/`) y pruebas | Nuevo en el PAA |
