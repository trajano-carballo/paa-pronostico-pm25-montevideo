# Registro de uso de Inteligencia Artificial

## Declaración

El equipo **sí utilizó** herramientas de inteligencia artificial generativa durante el desarrollo de este proyecto. Este archivo se actualiza de forma incremental durante todo el proceso, registrando los usos relevantes a medida que ocurren.

No se comparten con estas herramientas datos personales, sensibles, confidenciales ni restringidos. Las consultas al data warehouse se formulan sobre agregados estadísticos (cobertura, conteos, promedios), sin incluir información identificable de personas.

## Herramientas utilizadas

Coinciden con la declaración de uso de IA del informe final (`documentacion/informe_final.pdf`):

| Herramienta | Proveedor | Modelo o versión | Uso declarado en el informe |
|---|---|---|---|
| Gemini | Google | Gemini Notebook | Búsqueda de fuentes de información para justificar afirmaciones del informe (por ejemplo, documentos de la OMS) |
| Claude | Anthropic | Claude Opus 5.5 y Claude Sonnet 5.5 (incluye Claude Code) | Revisión de código y de cálculos; desarrollo de la prueba de sensibilidad, del módulo de pronóstico del dashboard y de sus pruebas; revisión y sugerencias de redacción del informe |

## Criterio general de uso

Las decisiones metodológicas del proyecto —formulación del problema, selección de variables, diseño de validación, elección de modelos, interpretación de resultados— son tomadas por el equipo y discutidas con el tutor. La IA se usa como apoyo para modificar texto, formular consultas de diagnóstico, revisar código y buscar referencias. Todo resultado se verifica antes de incorporarse al proyecto.

---

## Registro de usos

**Sobre las entradas C1 a C12 (Claude en claude.ai):**

> Reconstruidas a partir de las conversaciones guardadas en el proyecto de Claude del equipo. La fecha es la de la última actividad de cada conversación (aproximada). Los prompts son extractos textuales o paráfrasis fieles; las respuestas se resumen. En todos los casos, las decisiones finales las tomó el equipo, con las indicaciones del tutor y la información de la Intendencia como base.

### 2026-08-17 — Diagnóstico de cobertura de estaciones

**Prompt:**

> Necesito diagnosticar la viabilidad de usar Ciudad Vieja y Tres Cruces como estaciones de evaluación (sin reentrenamiento) para un modelo entrenado en Curva de Maroñas. Solo consultá y reportá, no modifiques nada. Para las tres estaciones y PM2.5: 1\) cadencia real de cada sensor, 2\) cobertura horaria en 2024, 2025, y específicamente en el período de test (2026-01-01 a 2026-05-25), 3\) cortes largos dentro de esa ventana.

**Respuesta (resumen):** la herramienta propuso una consulta SQL parametrizada para calcular completitud horaria por estación y período, y una tabla de cortes largos por estación.

**Uso dado:** la consulta propuesta fue ejecutada por el equipo directamente sobre el warehouse. Los resultados numéricos revelaron que Tres Cruces no registra PM2.5 en ningún período, dato no anticipado por la propuesta original y que obligó a reformular la evaluación de generalización usando únicamente Curva de Maroñas y Museo Romántico (Ciudad Vieja). Los números de cobertura fueron verificados de forma independiente antes de aceptarse.

---

### 2026-08-17 — Redistribución del cronograma de trabajo

**Prompt:**

> Hay que ajustar el cronograma según el comentario del tutor: en agosto la aprobación, planificación y verificación de recursos; en septiembre la preparación de datos, el protocolo de evaluación y las líneas base; en octubre el backtesting de los modelos, la selección y evaluación, y la integración del prototipo; en noviembre las correcciones, la documentación definitiva y la preparación de la defensa. Estas son las fechas oficiales de los entregables del curso, incorporalas a la tabla.

**Respuesta (resumen):** la herramienta propuso una tabla de cronograma con una fila por actividad, marcando el mes correspondiente y agregando en la columna de hito las fechas oficiales de los cuatro entregables y las dos presentaciones intermedias del curso.

**Uso dado:** TODO

**Cómo se verificó:** TODO

---

### C1 — 17–20/08/2026 — Claude (claude.ai)

**Para qué se usó:** Exploración de fuentes de datos y redacción de la propuesta (Entregable 1)

**Prompt (extracto o resumen):** Consultas sobre las fuentes disponibles (contaminantes, METAR de SUMU, normativa) y sobre si usar la dirección del viento medida en Carrasco: «no me conviene usar pq es tomado del aeropuerto de carrasco y las estaciones de contaminantes quedan en otros lados»

**Respuesta (resumen):** Explicó por qué la dirección del viento suele conservarse a escala urbana y cómo descomponerla en componentes u/v; resumió el Decreto 135/021

**Decisión del equipo y verificación:** El equipo decidió no definir la variable solo por el argumento, sino verificarla con los datos. Descartó NO2 por su cobertura y O3 como exógena, porque sus valores futuros no están disponibles al pronosticar. Los valores normativos se verificaron en el decreto.

---

### C2 — 28/08/2026 — Claude

**Para qué se usó:** Apoyo teórico para el marco conceptual (series temporales, variables exógenas, fuga temporal)

**Prompt (extracto o resumen):** Pedido de estructura y redacción de la introducción y el marco conceptual

**Respuesta (resumen):** Propuso grupos de variables exógenas, reglas para evitar la fuga temporal y configuraciones experimentales incrementales

**Decisión del equipo y verificación:** El equipo tomó la idea de comparar configuraciones incrementales (solo historia, después meteorología). Redactó el marco con sus palabras y contrastó cada afirmación con los artículos citados.

---

### C3 — 17/09/2026 — Claude

**Para qué se usó:** Orden de las etapas de preprocesamiento y código del notebook de preprocesamiento

**Prompt (extracto o resumen):** Consultas sobre el orden de outliers, imputación y agregación; ante la propuesta de consultar a la Intendencia: «no le vamos a dar vuelta con lo de la intendencia, nomas mencionar que usaremos el tratamiento de outliers que hizo rakholia y chau»

**Respuesta (resumen):** Justificó procesar la serie minutal antes de agregarla; aportó código para el filtro de Hampel y el rango válido de 0–500 µg/m³

**Decisión del equipo y verificación:** El equipo adoptó el orden (minutal antes que horario) y en esa etapa eligió el criterio de Rakholia et al. (2022). Más adelante corrigió la atribución: el filtro de Hampel es una adaptación propia, no de Rakholia (ver C4).

---

### C4 — 20/09/2026 — Claude

**Para qué se usó:** Revisión del análisis de outliers y elección de la línea base (Entregable 2)

**Prompt (extracto o resumen):** Revisión del notebook y de su justificación

**Respuesta (resumen):** Sugirió una regresión lineal y la persistencia estacional como líneas base, apoyándose en Rakholia et al. (2022)

**Decisión del equipo y verificación:** El equipo corrigió varias afirmaciones de la IA: el comentario del especialista en calidad del aire se refería a conservar picos explicados por el viento; la humedad salió del criterio porque no se conocía el sensor; la atribución del filtro de Hampel era incorrecta. Limitó el alcance a PM2.5 univariante.

---

### C5 — 21/09/2026 — Claude

**Para qué se usó:** Revisión de la redacción del análisis ACF/PACF del Entregable 2

**Prompt (extracto o resumen):** «y tiene sentido lo redactado? esta es la imagen»

**Respuesta (resumen):** Señaló que el texto simplificaba demasiado el corte de la PACF y la ubicación de los picos de la ACF

**Decisión del equipo y verificación:** El equipo comparó el texto con el gráfico y ajustó la redacción. Fijó los rezagos 1, 2, 3, 24 y 48 para la línea base.

---

### C6 — 01/10/2026 — Claude

**Para qué se usó:** Preparación de preguntas para la Intendencia y reformulación del tratamiento de outliers

**Prompt (extracto o resumen):** Pedido de preguntas para la reunión con el Servicio de Evaluación de la Calidad y Control Ambiental (ECCA) sobre los valores extremos de PM2.5

**Respuesta (resumen):** Redactó las preguntas. Después de la respuesta de la Intendencia, propuso el top-coding en el límite de calibración y adaptó el código del notebook

**Decisión del equipo y verificación:** La decisión se basó en la respuesta de la Intendencia (P. Franco, ECCA): los picos son reales y el sensor no está calibrado por encima de 1000 µg/m³. El equipo verificó el episodio del 20/03/2025 en el informe semanal 12/2025 y controló que la serie resultante coincidiera con la del repositorio (notebook 08).

---

### C7 — 17–20/10/2026 — Claude

**Para qué se usó:** Apoyo de código en los notebooks 02 a 06 (ACF/PACF, benchmark de interpolación, backtesting, preprocesamiento de la meteorología, modelos con exógenas)

**Prompt (extracto o resumen):** Pedidos de código por sección, pegando outputs y gráficos para revisarlos

**Respuesta (resumen):** Aportó código (por ejemplo, la PACF calculada solo con filas completas y la descomposición del viento en componentes u/v) y propuestas de comparación

**Decisión del equipo y verificación:** El equipo ejecutó y revisó cada celda en Colab. Tomó decisiones propias: probar «día del mes» con backtesting en lugar de descartarlo; interpolar hasta 3 h (Karimian et al., 2019); hacer la ablación solo con XGBoost; sacar del notebook la validación con Optuna. Corrigió además la cita de Blazakis et al. (2025), que usan seno y coseno y no componentes u/v.

---

### C8 — 17/10/2026 — Claude

**Para qué se usó:** Sugerencias de redacción para el capítulo de metodología del informe

**Prompt (extracto o resumen):** Pedido de revisión y redacción de las secciones 3.x

**Respuesta (resumen):** Propuso textos para las secciones de rezagos, líneas base y estrategias

**Decisión del equipo y verificación:** El equipo editó los textos y los contrastó con los notebooks y las fuentes.

---

### C9 — 24/10/2026 — Claude

**Para qué se usó:** Criterios de comparación con la literatura y desarrollo del módulo de pronóstico del dashboard

**Prompt (extracto o resumen):** «conviene solamente comparar el modelo final…»; «no inventes mucha cosa, ahora no vamos a cambiar la jugada y descargar datos de pronostico… Ahora toca hacer el dashboard»

**Respuesta (resumen):** Resumió los resultados de Quito, Rakholia, Prishtina y Wang y Du. Propuso la simulación con datos reales; programó el módulo de inferencia, la página de Streamlit y las 12 pruebas

**Decisión del equipo y verificación:** El equipo fijó qué comparar: solo trabajos hasta t+24, valores absolutos frente a Quito, Rakholia y Prishtina, y descarte de Beijing. Rechazó la propuesta de descargar pronósticos meteorológicos históricos. Desplegó el módulo en el servidor y verificó las predicciones contra el notebook 07.

---

### C10 — 24/10/2026 — Claude (claude.ai)

**Para qué se usó:** Desarrollo del notebook 08 (prueba de sensibilidad con valores crudos en lugar del top-coding).

**Prompt (extracto o resumen):** Pedido de implementar la prueba de sensibilidad prevista en la metodología, repitiendo el pipeline final y cambiando solo el tratamiento de los valores superiores a 1000 µg/m³.

**Respuesta (resumen):** Programó el notebook 08 con dos controles (la versión con top-coding reproduce la serie del repositorio y las métricas del notebook 07) y una interpretación de los resultados.

**Decisión del equipo y verificación:** La prueba estaba prevista en la metodología del proyecto. El equipo ejecutó el notebook en Colab y confirmó los mismos resultados. Reescribió la interpretación y la conclusión: la poca diferencia se explica porque el recorte afecta solo 11 horas, y el top-coding se mantiene por el límite de calibración del sensor, no por su efecto en el error.

---

### C11 — 25/10/2026 — Claude

**Para qué se usó:** Guía de estudio del equipo para la presentación

**Prompt (extracto o resumen):** Pedido de un resumen corto de todo el proyecto

**Respuesta (resumen):** Generó una guía con el resumen del proyecto y preguntas probables

**Decisión del equipo y verificación:** El equipo la usó para repasar y no la incorporó al informe.

---

### C12 — 02/12/2026 — Claude (claude.ai) y Claude Code

**Para qué se usó:** Revisión de las observaciones del tutor, organización del repositorio para la entrega final y prueba en el servidor

**Prompt (extracto o resumen):** Pedidos para revisar el repositorio, los notebooks y el informe y para preparar la entrega (ver las entradas de Claude Code en este registro)

**Respuesta (resumen):** Detectó inconsistencias de texto y armó la estructura, los tests, la verificación de resultados y el job del servidor

**Decisión del equipo y verificación:** El equipo revisó cada cambio antes del merge. Lanzó el job 142 en el servidor, que confirmó las métricas del informe sin reentrenar el modelo. Las correcciones del informe las hace el equipo.

---

### 2026-12-02 — Puesta a punto del repositorio para la entrega final (Claude Code)

- **Herramienta y modelo:** Claude Code (Anthropic), modelo Claude Opus 5.5 (`claude-opus-5-5`), extensión de VS Code.
- **Quién la usó:** César Carballo.
- **Datos compartidos:** el contenido del repositorio y la carpeta de paso `_entrantes/` (notebooks,
  modelo, resultados, informe y PDF de artículos). No se compartieron datos personales de
  terceros ni credenciales.

**Prompt (literal):** son dos mensajes. El primero es el documento
`prompt_claude_code_entrega_final.md`. El segundo es la respuesta a la tabla de inventario
(Fase 0).

<details>
<summary>Mensaje 1 — prompt_claude_code_entrega_final.md</summary>

```text
# Prompt para Claude Code — Puesta a punto del repo para la entrega final (PAA PM2.5)

## Contexto

Este repo es el Proyecto de Aprendizaje Automático (UTEC, LIDIA 2026): pronóstico horario de PM2.5 en Montevideo, t+1 a t+24. Equipo: César Carballo (dueño del repo, cuenta `trajano-carballo`), Gael Paulo y Bruno del Valle. Tutor: Pablo Cuña.

Modelo final: XGBoost recursivo, rezagos 1–24, 48 y 168, hora del día + 6 variables meteorológicas de SUMU. Se entrena con Curva de Maroñas 2024–2025 y se evalúa sin reentrenar en ene–may 2026 (validación temporal: Curva de Maroñas; espacial: Museo Romántico). La configuración congelada está en `configs/modelo_final.json`. Preprocesamiento: top-coding minutal en 1000 µg/m³, hora válida con ≥75 % de registros, interpolación lineal de huecos de hasta 3 h por partición.

`main` no se actualiza desde el 20/10/2026. El tutor pidió:
1. Repo completo y actualizado, contribuciones identificables por integrante, versión de entrega etiquetada y permisos verificados.
2. `registro_uso_IA.md` completo (prompts, respuestas, uso y verificación).
3. Reproducibilidad: README, dependencias e instrucciones de instalación, ejecución y verificación.
4. Solución final: modelo entrenado, artefactos, prototipo ejecutable sin reentrenar, pruebas de inferencia, notebooks y resultados de la evaluación final temporal y espacial.
5. Evidencias del servidor institucional con fecha, responsable, código, configuración y resultados.
6. Coherencia metodológica documentada.
7. Informe final en .docx y .pdf, trabajos relacionados (o referencias con enlaces si no se pueden redistribuir) y constancia del tutor.

La guía del curso (Entregable 4; apartados 4.1, 4.2, 4.4, 4.5, 5.4, 7 y 10.2) exige además que el repo del PAA se pueda entender y reproducir **sin combinar a mano con el repo del PID**, y que el README diga qué componentes vienen del PID y qué se modificó.

## Material de entrada: `_entrantes/`

Dejé todo en la carpeta `_entrantes/`, **dentro del repo**. Todavía no está en `.gitignore`.
- **Lo primero que tenés que hacer** es agregar `_entrantes/` a `.gitignore`, para que no se commitee nunca. Es una carpeta de paso: los archivos se copian desde ahí a su lugar definitivo.
- Contenido actual:
  - Notebooks finales con outputs (los nombres tienen espacios): `01 preprocesamiento`, `02 Analisis exploratorio de datos`, `03 modelos bases`, `04_seleccion_univariante_pm25`, `05 preprocesamiento_exogenas`, `06 modelos multivariantes`, `07 Evaluacion Final`, `08_Prueba_Sensibilidad`.
  - Salidas del notebook 07: `predicciones_test_2026.csv` (~22 MB), `modelo_final.joblib`, `modelo_final_info.json`.
  - Salidas del notebook 08: `sensibilidad_predicciones.csv` (~47 MB), `sensibilidad_metricas_globales.csv`, `sensibilidad_rmse_por_horizonte.csv`.
  - El informe final en .pdf y .docx.
  - `papers/`: los PDF de los trabajos relacionados. Los nombres son los de descarga de cada editorial. Qué hacer con cada uno está en la Fase 5.
- Al copiar los notebooks, renombralos sin espacios, en minúscula y con el número adelante: `01_preprocesamiento.ipynb`, `02_analisis_exploratorio.ipynb`, `03_modelos_base.ipynb`, `04_seleccion_univariante.ipynb`, `05_preprocesamiento_exogenas.ipynb`, `06_modelos_multivariantes.ipynb`, `07_evaluacion_final.ipynb`, `08_prueba_sensibilidad.ipynb`. Reemplazan a los viejos de `notebooks/`.
- Los CSV de más de 20 MB guardalos comprimidos (`.csv.gz`) y ajustá dónde se leen.
- **Faltan** estos archivos. Si no aparecen, dejá `TODO` y listalos en el reporte final:
  - Código del módulo «Pronóstico PM2,5» del dashboard (Streamlit) y sus 12 pruebas del pipeline de inferencia. Llega en una segunda tanda (ver Fase 3).
  - Constancia de seguimiento del tutor.
  - Exports de los chats con IA (Claude, ChatGPT, Gemini) para el registro.
  - `scripts/exportar_datos_originales.py` y `etl/download.py` del PID.
  - Figura `fig_topcoding_20250320.png` (opcional).

Ya hice a mano estas correcciones en los notebooks. Verificalas y no las rehagas:
- 01: el archivo que se guarda y se descarga pasó a llamarse `pm25_horario_preprocesado.csv`. En la sección 8, el número de horas interpoladas pasó de 22 a 25.
- 03: los huecos interpolados dicen "hasta 3 h" y no 2 h. Hay una aclaración de que las cifras son preliminares y las del informe salen del 04.
- 07: la sección 10 explica qué modelo se guarda y por qué es equivalente al del backtesting.
- 08: la interpretación y la conclusión se reescribieron.

## Reglas de trabajo

- **Git:** trabajá en una rama nueva `entrega-final`. Hacé los commits con mi usuario (el `git config` actual), chicos y uno por tema, con mensaje descriptivo en español. **No hagas push ni merge a `main` sin preguntarme.** No cambies `user.name` ni `user.email` y no reescribas la historia.
- **No inventes nada:** ni prompts o respuestas del registro de IA, ni logs del servidor, ni la constancia del tutor, ni métricas, ni quién hizo qué. Si falta algo, dejá un `TODO:` visible.
- **Antes de borrar o mover archivos que ya están versionados**, mostrame la lista y esperá mi OK.
- **Seguridad y tamaño:** no subas credenciales, tokens ni archivos de más de 50 MB. Revisá los outputs de los notebooks por si tienen secretos o rutas personales.
- **Semilla:** fija en 42 en todo lo nuevo.
- **Textos:** en español, con palabras sencillas.
- **Comandos:** cada bloque de comandos de terminal que me des empieza con un comentario que diga si requiere "Permisos de Admin" o "Usuario Estándar".

## Fase 0 — Inventario (solo lectura)

1. Listá el repo y `_entrantes/`.
2. Para cada notebook entrante, indicá qué lee, qué escribe, si depende de `google.colab` y si tiene outputs.
3. Mostrame una tabla **archivo → acción** (mantener / reemplazar / mover a histórico / agregar / falta) y esperá mi OK.

Incoherencias del repo viejo que ya conozco. Confirmalas y resolvelas:
- `docs/preprocesamiento.md` describe el pipeline viejo (outliers de validez y contextuales). El criterio final es el top-coding. Movelo a `documentacion/historico/`, con una nota arriba que diga que fue reemplazado y por qué. Escribí `documentacion/preprocesamiento.md` con el criterio final, sacando el contenido de los notebooks 01 y 05.
- `data/raw/datos_originales_reporte.md` cita scripts que no están en el repo: enlace al repo del PID + `TODO`.
- `experiments/servidor/20260920_170006/` es la línea base del Entregable 2 (SGD, rezagos 1,2,3,24,48, semilla 2026). Queda como evidencia histórica y se documenta así. No la "actualices".

## Fase 1 — Estructura y notebooks

[árbol de carpetas: README.md, CONTRIBUCIONES.md, registro_uso_IA.md, requirements.txt, .gitignore,
configs/modelo_final.json, data/raw/ data/processed/ data/README.md, notebooks/01_… a 08_…, src/pm25/,
models/, app/, tests/ tests/resultados/, experiments/registro_experimentos.md experiments/servidor/,
results/, scripts/, documentacion/]

1. Copiá los notebooks con sus nombres nuevos y **sin borrar los outputs**. No los vuelvas a ejecutar: el 04 tarda mucho y los outputs son la evidencia.
2. Los notebooks leen de `raw.githubusercontent.com/.../main/`. Cambialo para que:
   - en Colab, cloneen el repo en el tag de entrega y lean desde ahí;
   - en local, usen rutas relativas.

   Las llamadas `from google.colab import files` / `files.download` van dentro de `if IN_COLAB:`. Si editás código de una celda, no toques sus outputs. Hacé un commit aparte que diga que el cambio es solo de rutas.
3. Copiá a `models/` el joblib y el info, y a `results/` las predicciones y los CSV de sensibilidad.

## Fase 2 — Modelo, artefactos y pipeline de inferencia

1. **`models/metadata.json`:** fecha, commit, versiones (skforecast 0.24.0, scikit-learn 1.6.1, xgboost 3.4.1), semilla y SHA-256 del modelo y de los CSV de entrada. Que incluya y respete el contenido de `modelo_final_info.json`.
2. **`src/pm25/`:** extraé del notebook 07 (y del módulo del dashboard, si aparece) las funciones de inferencia, sin cambiar la lógica:
   - validar la entrada;
   - cargar el modelo y la configuración;
   - armar la ventana de 168 h y las exógenas de las 24 h siguientes con el mismo preprocesamiento;
   - pronosticar de t+1 a t+24.

   **Verificá que el joblib cargado dé predicciones idénticas** a `results/predicciones_test_2026.csv` en una muestra de orígenes de cada estación.
3. **`scripts/verificar_resultados.py`:** carga el modelo guardado (sin reentrenar), vuelve a calcular el MAE y el RMSE de la evaluación final y los compara con los del informe, con tolerancia de 0,01. Valores esperados:
   - Curva de Maroñas, XGBoost: MAE 6,84, RMSE 13,72, 78.840 casos comunes.
   - Museo Romántico: MAE 5,66, RMSE 10,49, 74.094 casos.
   - Líneas base: Lineal + hora 8,29 / 15,77 y 6,56 / 12,25; persistencia 9,31 / 20,34 y 6,35 / 15,98.

   Si algo no coincide, **no ajustes nada**: avisame con el detalle.

## Fase 3 — Prototipo (TRL 5)
[...]
## Fase 4 — Pruebas del pipeline de inferencia
[...]
## Fase 5 — Documentación
[...]
## Fase 6 — Servidor institucional
[...]
## Fase 7 — Contribuciones de cada integrante
[...]
## Fase 8 — Verificación y cierre
[...]
## Reporte final
[...]
```

Se resumieron, entre corchetes, el árbol de carpetas de la Fase 1, las fases 3 a 8 y el reporte
final. El resto es literal. El texto completo está en el archivo original del prompt. TODO: guardar ese archivo en `documentacion/prompts/` si se quiere
el texto íntegro en el repo.

</details>

<details>
<summary>Mensaje 2 — respuesta a la tabla de inventario</summary>

```text
OK a los tres puntos:

1. Sí: mové docs/preprocesamiento.md a documentacion/historico/preprocesamiento_pipeline_anterior.md con la nota arriba, borrá los tres notebooks con nombres viejos (se reemplazan por los nuevos) y eliminá docs/.
2. Sí, corregí las dos frases: en la conclusión de la sección 8 del 01, "22" pasa a "25", y en el comentario de código del 03, "≤2 h" pasa a "≤3 h". Editá solo el texto, sin ejecutar las celdas y sin tocar los outputs.
3. Sí, seguí con el resto de la tabla como está. Lo del zip de papers está bien: extraé solo los 8 PDF abiertos con los nombres nuevos.

Sobre la entrada del 17/08 del registro de IA sin "Uso dado": dejala con el TODO, no completes nada.
```

</details>

**Respuesta (resumen fiel):** la herramienta trabajó en la rama `entrega-final`, con un commit por tema:
- hizo el inventario y marcó dos frases desactualizadas en los notebooks 01 y 03;
- copió y renombró los notebooks sin tocar sus outputs, y cambió solo las rutas (Colab/local);
- agregó el modelo, los resultados (comprimidos), `models/metadata.json` y el pipeline `src/pm25/`, extraído del notebook 07;
- escribió `scripts/verificar_resultados.py`, 35 pruebas, `requirements.txt`, el registro de experimentos, el job del servidor con sus instrucciones y la documentación;
- encontró que el modelo, guardado en Linux, no cargaba en Windows. La causa es el formato del estado del generador aleatorio de XGBoost. Propuso adaptarlo en memoria al cargar, sin modificar el archivo;
- avisó que xgboost 3.4.1 exige Python 3.12 o superior y que en la declaración de IA del informe falta completar la fila de ChatGPT.

**Uso dado:** los archivos generados se incorporaron al repositorio en la rama `entrega-final`, a
revisar por el equipo antes del merge a `main`.

**Cómo se verificó:**
- `scripts/verificar_resultados.py` recalcula, con el modelo guardado y sin reentrenar, los 78.840 y 74.094 casos comunes y las 12 métricas del informe (diferencias ≤ 0,005). Las predicciones coinciden con las guardadas (máx. 1,4e-14).
- `pytest`: 35 de 35 pruebas pasan. También pasan en un entorno limpio instalado desde `requirements.txt`.
- Se comprobó que los outputs de los notebooks quedaron idénticos después de editar las rutas y que los 8 PDF son copias exactas de los del zip.
- TODO: revisión humana del equipo de los textos generados (README, instrucciones y documentación).

---


### 2026-12-02 — Segunda tanda: prototipo, modelo del servidor y evidencias (Claude Code)

- **Herramienta y modelo:** Claude Code (Anthropic), modelo Claude Opus 5.5 (`claude-opus-5-5`), extensión de VS Code.
- **Quién la usó:** César Carballo.
- **Datos compartidos:** el repositorio y `_entrantes/segunda_tanda/`, con el módulo del
  prototipo, el modelo del servidor, los logs Slurm del grupo y `download.py` del PID. No se
  compartieron credenciales: `dashboard/app.py` del PID se usó solo como referencia y no se copió.

**Prompts (literales):** primero, dos mensajes cortos entre tandas. Después, el documento de la segunda tanda.

<details>
<summary>Mensajes entre tandas</summary>

```text
Sacá de CONTRIBUCIONES.md la línea "(Las filas de Gael y Bruno las agregan ellos desde su cuenta.)" para que el archivo termine en la fila de César con un salto de línea. Commit y push directo a main ahora, antes de que Gael y Bruno hagan su commit.
```

Mensaje anterior (aprobación del merge):

```text
OK al merge y al push. Antes del merge, en entrega-final:

1. Reemplazá CONTRIBUCIONES.md por exactamente esto (con salto de línea al final del archivo):
[texto de CONTRIBUCIONES.md, tal como quedó en el repo]

2. Fecha de entrenamiento del modelo: 2026-12-02, en Google Colab (notebook 07). Agregala en models/metadata.json.
3. La prueba en Linux con WSL dejala; la cubre el job del servidor.

Después hacé el merge y el push. Cualquier cambio posterior, en una rama nueva creada desde main actualizado (git pull primero).
```

</details>

<details>
<summary>prompt_segunda_tanda.md</summary>

```text
Segunda tanda. Descomprimí `segunda_tanda.zip` en `_entrantes/segunda_tanda/`. Viene del servidor de UTEC (JupyterLab en `/app`): ahí corre el dashboard del PID con el prototipo integrado. Trabajá en una rama nueva creada desde `main` actualizado (`git pull` primero), porque Gael y Bruno están commiteando en `main`.

## Qué hay en `_entrantes/segunda_tanda/`

- **`prototipo_servidor/pronostico/`**: el módulo «Pronóstico PM2,5» tal como corre en el servidor (`inferencia.py`, `vista.py`, `__init__.py`) y sus pruebas (`tests/test_inferencia.py`: 11 funciones; `test_flujo_completo` está parametrizada por estación, así que son **12 casos**, que son las "12 pruebas" del informe). En `artefactos/models/` está el modelo que **usa el prototipo desplegado** (`modelo_final.joblib` del 23/10/2026).
- **`prototipo_servidor/dashboard/app.py`**: el dashboard completo del PID, solo como referencia. El prototipo se integra en las líneas de import de `pronostico` (≈17-27) y en la llamada `mostrar_pronostico()` (≈1325). **No lo copies al repo**: el resto es del PID y se conecta a PostgreSQL/MongoDB.
- **`prototipo_servidor/dashboard/requirements.txt`** y **`lanzador/app.py`**: muestran el entorno del servidor: `xgboost-cpu==3.2.0`, `scikit-learn==1.6.1`, `skforecast==0.24.0`. `inferencia.py` exige sklearn y skforecast exactos y con xgboost solo avisa si la versión difiere.
- **`prototipo_servidor/estado_git_pid_servidor.txt`** y **`fechas_modificacion_servidor.txt`**: el repo del PID es `https://git.utec.edu.uy/santiago.paulo/proyecto-bdd.git`. El módulo de pronóstico **nunca se commiteó** en ese repo: en el servidor figura como archivo sin seguimiento, y `dashboard/app.py` como modificado. Las fechas de los archivos (23 y 24/10/2026) son la evidencia del despliegue.
- **`pid/etl/download.py`**: el script de descarga del PID (uno de los TODO). `exportar_datos_originales.py` no está en el servidor.
- **`servidor_evidencias/`**: todo lo del servidor Slurm. Están los `.sbatch` generados, los `.out` de los jobs 121, 122 y 134, las solicitudes (`submitted/`), los scripts `train_modelo_base_pm25.py` y `train_keras_test.py` y las carpetas de resultados. Incluye:
  - la prueba básica del servidor del 20/07 (Entregable 1, job 15, imagen con GPU);
  - el job 121, que terminó sin resultados (intento fallido);
  - el job 134, que repitió el 122 con resultados idénticos.

## Tareas

[1. Modelo · 2. Prototipo en app/ · 3. Tests originales · 4. Compatibilidad con el servidor ·
 5. Evidencias del servidor · 6. Prototipo desplegado · 7. PID — texto completo en el archivo original]

Al terminar, mostrame el resumen, el árbol de rutas cambiadas y los TODO que siguen. No hagas merge a `main` sin mi OK.
```

Las tareas 1 a 7 quedaron resumidas entre corchetes; el resto es literal. TODO: guardar
`prompt_segunda_tanda.md` completo en `documentacion/prompts/` si se quiere el texto íntegro.

</details>

**Respuesta (resumen fiel):** la herramienta hizo esto en la rama `segunda-tanda`:
- **Modelo del servidor:** verificó que da las mismas métricas, casos comunes y predicciones. Comprobó que su booster de XGBoost es idéntico byte a byte al reentrenado el 2026-12-02 (solo cambian fechas y la versión de Python en los metadatos de skforecast). Lo puso en `models/`.
- **Prototipo y pruebas:** copió el módulo a `app/` y las 12 pruebas a `tests/test_prototipo.py`, con dos adaptaciones: rutas y carga en Windows.
- **Versiones:** agregó a `src/pm25` el mismo control de versiones que el módulo, y comprobó con xgboost-cpu 3.2.0 que todo coincide.
- **Servidor:** copió las evidencias de los jobs 15, 121, 122 y 134 y escribió `verificacion_final_pm25.py` para `submit_cpu`.
- **Documentación:** documentó el despliegue y el PID.

**Uso dado:** los archivos quedaron en la rama `segunda-tanda`, a revisar por el equipo antes del merge.

**Cómo se verificó:**
- 49 de 49 pruebas pasan, con xgboost 3.4.1 y con xgboost-cpu 3.2.0;
- `verificar_resultados.py` coincide con el informe usando el modelo del servidor;
- `streamlit run app/app.py` levanta, y AppTest responde con una fecha de cada estación;
- el job del servidor se probó en local de punta a punta (`resultado=OK`).

TODO: falta probar el job en el servidor, con Python 3.10. Falta también la revisión del equipo.

---

## Gemini

### G1 — ago–nov 2026 — Gemini (Google)

**Para qué se usó:** Búsqueda de fuentes de información para justificar afirmaciones del informe (por ejemplo, documentos de la OMS sobre el PM2,5 y sus efectos en la salud)

**Prompt (extracto o resumen):** Pedidos de fuentes oficiales y artículos sobre los efectos del material particulado y los valores guía de la OMS

**Respuesta (resumen):** Devolvió enlaces y resúmenes de documentos

**Decisión del equipo y verificación:** El equipo leyó cada fuente original y citó solo el documento primario (por ejemplo, OMS, 2021).

---

## Pendientes

- **TODO:** Actualizar la declaración de IA del informe: sacar la fila de ChatGPT y describir Gemini como búsqueda de fuentes.
