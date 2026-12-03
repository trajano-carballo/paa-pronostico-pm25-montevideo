# Datos

| Carpeta | Archivo | Contenido | Filas | Lo genera |
|---|---|---|---|---|
| `raw/` | `pm25_original.csv.gz` | PM2.5 por minuto de Curva de Maroñas (2024-01-01 a 2026-05-25) y Museo Romántico (2026-01-01 a 2026-05-25), sin procesar | 1.314.267 | Export del warehouse del PID (ver abajo) |
| `raw/` | `meteorologia_original.csv` | METAR horario de SUMU (Aeropuerto de Carrasco), sin procesar | 20.977 | Export del warehouse del PID |
| `raw/` | `datos_originales_reporte.md` | Reporte de la extracción: rangos, columnas, faltantes y criterios | — | Export del warehouse del PID |
| `processed/` | `pm25_horario_preprocesado.csv` | Serie horaria con top-coding, horas válidas e interpolación de huecos de hasta 3 h | 24.504 | `notebooks/01_preprocesamiento.ipynb` |
| `processed/` | `meteorologia_horaria_preprocesada.csv` | 6 variables meteorológicas horarias, limpias e interpoladas | 21.024 | `notebooks/05_preprocesamiento_exogenas.ipynb` |

Los SHA-256 de todos estos archivos están en [`../models/metadata.json`](../models/metadata.json).
El preprocesamiento se explica en [`../documentacion/preprocesamiento.md`](../documentacion/preprocesamiento.md).

## Fuentes

- **PM2.5:** «Monitoreo de material particulado (PM 2.5)», Intendencia de Montevideo – ECCA
  (Catálogo de Datos Abiertos): <https://catalogodatos.gub.uy/dataset/intendencia-montevideo-datos-por-estacion-pm-2-5>.
  Catálogo de la red de calidad del aire: <https://ckan.montevideo.gub.uy/organization/calidad-del-aire>.
- **Meteorología:** reportes METAR de la estación SUMU, descargados del Iowa Environmental Mesonet
  (Iowa State University): <https://mesonet.agron.iastate.edu/request/download.phtml>.

Los dos conjuntos se cargaron en el warehouse del Proyecto de Ingeniería de Datos (PID) con su ETL
y se exportaron a `raw/` sin modificar. Los scripts de descarga y exportación
(`etl/download.py` y `scripts/exportar_datos_originales.py`) son del repo del PID.
Repo del PID: <https://git.utec.edu.uy/santiago.paulo/proyecto-bdd.git>. `etl/download.py` está
copiado en [`../scripts/pid/`](../scripts/pid/README.md). Los datos de 2026 se cargaron en el warehouse del PID en un entorno local del equipo, y desde ahí se exportaron los archivos de `data/raw/`. El script de exportación (`scripts/exportar_datos_originales.py`) no se conserva en este repo.

## Licencia y cita

- **PM2.5:** los datos del conjunto «Monitoreo de material particulado (PM 2.5)» (Intendencia de
  Montevideo – ECCA) tienen **Licencia de Datos Abiertos del Gobierno de Uruguay (DAG)**. Fuente:
  <https://catalogodatos.gub.uy/dataset/intendencia-montevideo-datos-por-estacion-pm-2-5>.
- **Meteorología (METAR de SUMU):** Iowa Environmental Mesonet, Iowa State University.
  <https://mesonet.agron.iastate.edu/request/download.phtml>.

## Cómo obtenerlos

Ya están versionados en este repo: al clonarlo quedan disponibles. No hace falta el warehouse
del PID para reproducir los notebooks ni la evaluación. Para regenerar `processed/` desde `raw/`,
ejecutá los notebooks 01 y 05.
