# Scripts del Proyecto de Ingeniería de Datos (PID)

**Origen:** estos archivos son del repo del PID,
<https://git.utec.edu.uy/santiago.paulo/proyecto-bdd.git>. Se copiaron sin modificar desde
el servidor de UTEC (`/app/proyecto-bdd`) el 2026-12-02, para que este repo documente de dónde
salen los datos. No se usan para reproducir el PAA: los datos ya están en `data/raw/`.

| Archivo | Ruta en el PID | Qué hace |
|---|---|---|
| [`download.py`](download.py) | `etl/download.py` | Descarga los conjuntos públicos que usa el ETL: NO2, O3, PM2.5 y *Cladosporium* del catálogo de datos abiertos de la Intendencia de Montevideo, y METAR de SUMU del Iowa Environmental Mesonet |

SHA-256 de `download.py`: `9ce7e31354a6e0d85eb9ae1cdd031f85ed9ee08c295663902f05e4e9ab871787`.

## Notas

- Esta versión de `download.py` baja datos de **2024 y 2025**. Los datos de enero a mayo de 2026
  que usa este proyecto entraron al warehouse por otra vía o con otra versión del script.
  TODO: documentar cómo se cargaron los datos de 2026.
- `scripts/exportar_datos_originales.py` (el export del warehouse a `data/raw/`) **no está en el
  servidor**. TODO: recuperarlo si existe en otra copia del PID.
