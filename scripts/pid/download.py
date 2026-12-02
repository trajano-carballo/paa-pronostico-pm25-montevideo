"""Descarga los datasets publicos requeridos por el pipeline de calidad del aire."""

from __future__ import annotations

import argparse
import os
import shutil
import ssl
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ArchivoDataset:
    conjunto: str
    nombre_archivo: str
    url: str

    @property
    def dataset(self) -> str:
        return self.conjunto

    @property
    def filename(self) -> str:
        return self.nombre_archivo


BASE_MONTEVIDEO = "https://ckan-data.montevideo.gub.uy/dataset"
DESCARGAS = (
    ArchivoDataset("no2", "no2_01_2024_04_2024.csv", f"{BASE_MONTEVIDEO}/bd346fc1-3251-48de-b36a-e57596b250c7/resource/9477c506-234a-47a0-a067-b9f7e214d68c/download/no2_01_2024_04_2024.csv"),
    ArchivoDataset("no2", "no2_05_2024_08_2024.csv", f"{BASE_MONTEVIDEO}/bd346fc1-3251-48de-b36a-e57596b250c7/resource/cd458e42-a2ee-4874-b566-87a53b944ed8/download/no2_05_2024_08_2024.csv"),
    ArchivoDataset("no2", "no2_09_2024_12_2024.csv", f"{BASE_MONTEVIDEO}/bd346fc1-3251-48de-b36a-e57596b250c7/resource/a3c39058-bc12-471e-abcd-f5c12ef0f4c5/download/no2_09_2024_12_2024.csv"),
    ArchivoDataset("no2", "no2_01_2025_04_2025.csv", f"{BASE_MONTEVIDEO}/bd346fc1-3251-48de-b36a-e57596b250c7/resource/1a391096-0628-4490-8ab5-5c314e91e7a1/download/no2_01_2025_04_2025.csv"),
    ArchivoDataset("no2", "no2_05_2025_08_2025.csv", f"{BASE_MONTEVIDEO}/bd346fc1-3251-48de-b36a-e57596b250c7/resource/b8a0f77f-9841-4689-85f8-590e19fc6cce/download/no2_05_2025_08_2025.csv"),
    ArchivoDataset("no2", "no2_09_2025_12_2025.csv", f"{BASE_MONTEVIDEO}/bd346fc1-3251-48de-b36a-e57596b250c7/resource/d96eaa80-ee50-4b4b-883e-39ef74924a4b/download/no2_09_2025_12_2025.csv"),
    ArchivoDataset("o3", "o3_01_2024_04_2024.csv", f"{BASE_MONTEVIDEO}/70a1a63d-4157-43c0-9ae6-00fc14dae29a/resource/a97d7ffb-be66-4438-8de8-fa4c7cacf66c/download/o3_01_2024_04_2024.csv"),
    ArchivoDataset("o3", "o3_05_2024_08_2024.csv", f"{BASE_MONTEVIDEO}/70a1a63d-4157-43c0-9ae6-00fc14dae29a/resource/e5d34ea0-6f21-410c-9085-bf913fbdede8/download/o3_05_2024_08_2024.csv"),
    ArchivoDataset("o3", "o3_09_2024_12_2024.csv", f"{BASE_MONTEVIDEO}/70a1a63d-4157-43c0-9ae6-00fc14dae29a/resource/7f650358-e61a-434c-8953-e2c08ca0f738/download/o3_09_2024_12_2024.csv"),
    ArchivoDataset("o3", "o3_01_2025_04_2025.csv", f"{BASE_MONTEVIDEO}/70a1a63d-4157-43c0-9ae6-00fc14dae29a/resource/a33889b6-a121-415d-aa9c-907c28ee7bfd/download/o3_01_2025_04_2025.csv"),
    ArchivoDataset("o3", "o3_05_2025_08_2025.csv", f"{BASE_MONTEVIDEO}/70a1a63d-4157-43c0-9ae6-00fc14dae29a/resource/31628cd8-7222-4c69-b017-6584f0eaef75/download/o3_05_2025_08_2025.csv"),
    ArchivoDataset("o3", "o3_09_2025_12_2025.csv", f"{BASE_MONTEVIDEO}/70a1a63d-4157-43c0-9ae6-00fc14dae29a/resource/617a4db8-5529-4929-90ca-79eef993cae6/download/o3_09_2025_12_2025.csv"),
    ArchivoDataset("pm25", "pm_2_5_01_2024_04_2024.csv", f"{BASE_MONTEVIDEO}/b9904d06-d466-4a2a-b582-ec01c6700a3c/resource/331d6142-dbd3-40e0-bb0d-d44b411aac3e/download/pm_2_5_01_2024_04_2024.csv"),
    ArchivoDataset("pm25", "pm_2_5_05_2024_08_2024.csv", f"{BASE_MONTEVIDEO}/b9904d06-d466-4a2a-b582-ec01c6700a3c/resource/26cfdc3e-355f-4315-9d1e-2fc33949a9b9/download/pm_2_5_05_2024_08_2024.csv"),
    ArchivoDataset("pm25", "pm_2_5_09_2024_12_2024.csv", f"{BASE_MONTEVIDEO}/b9904d06-d466-4a2a-b582-ec01c6700a3c/resource/6b6ab007-766d-4f04-918a-a9f12e8d19b3/download/pm_2_5_09_2024_12_2024.csv"),
    ArchivoDataset("pm25", "pm_2_5_01_2025_04_2025.csv", f"{BASE_MONTEVIDEO}/b9904d06-d466-4a2a-b582-ec01c6700a3c/resource/ccd31722-3c86-4eb3-83b9-1ca104283a86/download/pm_2_5_01_2025_04_2025.csv"),
    ArchivoDataset("pm25", "pm_2_5_05_2025_08_2025.csv", f"{BASE_MONTEVIDEO}/b9904d06-d466-4a2a-b582-ec01c6700a3c/resource/2dc85f2f-3b5b-45ac-a7e0-6dba9534c63a/download/pm_2_5_05_2025_08_2025.csv"),
    ArchivoDataset("pm25", "pm_2_5_09_2025_12_2025.csv", f"{BASE_MONTEVIDEO}/b9904d06-d466-4a2a-b582-ec01c6700a3c/resource/03511db5-bbab-4b73-90a6-19fb94a91f7b/download/pm_2_5_09_2025_12_2025.csv"),
    ArchivoDataset("cladosporium", "medidas_monitoreo_2024.csv", f"{BASE_MONTEVIDEO}/49511984-8111-4848-afd6-48275b054f95/resource/acfae25e-21b9-4ea1-ac5b-d2f3082c9fe4/download/medidas_de_monitoreo_2024.csv"),
    ArchivoDataset("cladosporium", "medidas_monitoreo_2025.csv", f"{BASE_MONTEVIDEO}/49511984-8111-4848-afd6-48275b054f95/resource/8f1308ca-050a-4db1-b186-05ce7acf3694/download/medidas_de_monitoreo_2025.csv"),
    ArchivoDataset("cladosporium", "metadatos_estacion_muestreo.csv", f"{BASE_MONTEVIDEO}/49511984-8111-4848-afd6-48275b054f95/resource/de12870d-3a0d-45dc-923b-47b93033befb/download/metadatos-estacion-de-muestreo.csv"),
    ArchivoDataset("cladosporium", "metadatos_datos_aeropalinologicos.csv", f"{BASE_MONTEVIDEO}/49511984-8111-4848-afd6-48275b054f95/resource/2f0a3dd3-2430-4796-b344-4afcf2797621/download/metadatos-datos-aeropalinologicos.csv"),
    ArchivoDataset(
        "clima",
        "clima_sumu_2024_2025.csv",
        "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?network=UY__ASOS&station=SUMU&data=tmpc&data=relh&data=drct&data=sknt&year1=2024&month1=1&day1=1&year2=2025&month2=12&day2=31&tz=Etc%2FUTC&format=onlycomma&latlon=no&elev=no&missing=M&trace=T&direct=yes&report_type=3&report_type=4",
    ),
)
CONJUNTOS_DATOS = sorted({archivo.conjunto for archivo in DESCARGAS})


def seleccionar_archivos(conjunto: str) -> list[ArchivoDataset]:
    if conjunto == "all":
        return list(DESCARGAS)
    return [archivo for archivo in DESCARGAS if archivo.conjunto == conjunto]


def descargar_archivo(
    archivo: ArchivoDataset, raiz: Path, forzar: bool, contexto_ssl: ssl.SSLContext
) -> str:
    destino = raiz / archivo.conjunto / archivo.nombre_archivo
    if destino.exists() and not forzar:
        return f"OMITIDO {destino} (ya existe)"

    destino.parent.mkdir(parents=True, exist_ok=True)
    solicitud = urllib.request.Request(
        archivo.url,
        headers={"User-Agent": "proyecto-bdd-2026/1.0"},
    )
    ruta_temporal: Path | None = None
    try:
        with urllib.request.urlopen(solicitud, timeout=120, context=contexto_ssl) as respuesta:
            with tempfile.NamedTemporaryFile(
                dir=destino.parent, delete=False, suffix=".part"
            ) as archivo_temporal:
                ruta_temporal = Path(archivo_temporal.name)
                shutil.copyfileobj(respuesta, archivo_temporal)
        ruta_temporal.replace(destino)
    except (OSError, urllib.error.URLError) as error:
        if ruta_temporal and ruta_temporal.exists():
            ruta_temporal.unlink()
        raise RuntimeError(f"No se pudo descargar {archivo.nombre_archivo}: {error}") from error

    return f"OK      {destino}"


def crear_parser() -> argparse.ArgumentParser:
    analizador = argparse.ArgumentParser(description=__doc__)
    analizador.add_argument(
        "--dataset",
        "--conjunto",
        dest="conjunto",
        choices=["all", *CONJUNTOS_DATOS],
        default="all",
        help="Fuente a descargar (por defecto: all).",
    )
    analizador.add_argument(
        "--output-root",
        "--salida",
        dest="raiz_salida",
        type=Path,
        default=Path(os.getenv("DATA_RAW_DIR", "data/raw")),
        help="Directorio donde se guardan las carpetas raw por fuente.",
    )
    analizador.add_argument(
        "--force",
        "--forzar",
        dest="forzar",
        action="store_true",
        help="Sobrescribe archivos existentes.",
    )
    analizador.add_argument(
        "--list",
        "--listar",
        dest="listar",
        action="store_true",
        help="Lista las descargas configuradas sin descargar.",
    )
    analizador.add_argument(
        "--ca-bundle",
        "--certificado-ca",
        dest="certificado_ca",
        type=Path,
        help="Certificado CA para entornos que interceptan trafico HTTPS.",
    )
    analizador.add_argument(
        "--insecure",
        "--inseguro",
        dest="inseguro",
        action="store_true",
        help="Desactiva la verificacion TLS solo para fuentes publicas confiables.",
    )
    return analizador


def main() -> int:
    argumentos = crear_parser().parse_args()
    seleccionados = seleccionar_archivos(argumentos.conjunto)
    if argumentos.listar:
        for archivo in seleccionados:
            print(f"{archivo.conjunto:13} {archivo.nombre_archivo}")
        return 0

    if argumentos.inseguro:
        print("ADVERTENCIA: la verificacion del certificado TLS esta desactivada.", file=sys.stderr)
        contexto_ssl = ssl._create_unverified_context()
    else:
        contexto_ssl = ssl.create_default_context(
            cafile=str(argumentos.certificado_ca) if argumentos.certificado_ca else None
        )

    try:
        for archivo in seleccionados:
            print(descargar_archivo(archivo, argumentos.raiz_salida, argumentos.forzar, contexto_ssl))
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


# Alias de compatibilidad para imports anteriores.
DatasetFile = ArchivoDataset
BASE_MVD = BASE_MONTEVIDEO
DOWNLOADS = DESCARGAS
DATASETS = CONJUNTOS_DATOS
build_parser = crear_parser


def select_files(dataset: str) -> list[ArchivoDataset]:
    return seleccionar_archivos(dataset)


def download_file(
    item: ArchivoDataset, root: Path, force: bool, ssl_context: ssl.SSLContext
) -> str:
    return descargar_archivo(item, root, force, ssl_context)


if __name__ == "__main__":
    raise SystemExit(main())
