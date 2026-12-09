"""Ingesta reproducible mediante snapshot público o fuentes oficiales."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import stat
import sys
import zipfile

from loguru import logger

from proyecto_agronomia.config import (
    DATA_DIR,
    DATA_SNAPSHOT_BYTES,
    DATA_SNAPSHOT_SHA256,
    DATA_SNAPSHOT_URL,
    PROJ_ROOT,
)


SNAPSHOT_CACHE_DIR = PROJ_ROOT / ".cache" / "agronomia"
SNAPSHOT_CACHE_PATH = SNAPSHOT_CACHE_DIR / "data_snapshot.zip"
PRODUCTOS_SNAPSHOT = (
    Path("raw/agricultura"),
    Path("raw/edafologia/serie_iii"),
    Path("raw/inegi/uso_suelo_vegetacion"),
    Path("raw/mapbiomas/00"),
    Path("interim/inegi/municipios_mexico_inegi.geojson"),
    Path("interim/inegi/uso_suelo_vegetacion/zonas_agricolas_inegi.parquet"),
    Path("interim/inegi/uso_suelo_vegetacion/puntos_inegi_celdas_nasa.parquet"),
    Path(
        "processed/clima_nasa/zonas_agricolas_inegi/"
        "clima_celdas_mensual_2002_2025.parquet"
    ),
)


def argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--origen",
        choices=("auto", "drive", "fuentes"),
        help=(
            "Origen de los datos. Sin este argumento se pregunta de forma "
            "interactiva; 'auto' intenta Drive y después las fuentes oficiales."
        ),
    )
    return parser.parse_args()


def seleccionar_origen(origen: str | None) -> str:
    if origen is not None:
        return origen
    if not sys.stdin.isatty():
        print("Entrada no interactiva: se usará Drive con fallback oficial.")
        return "auto"

    print("\nSelecciona el origen de los datos:")
    print("  1. Snapshot público de Google Drive (más rápido)")
    print("  2. Fuentes oficiales DGSIAP, INEGI, MapBiomas y NASA POWER")
    while True:
        respuesta = input("Opción [1]: ").strip().lower()
        if respuesta in {"", "1", "drive", "d"}:
            return "drive"
        if respuesta in {"2", "fuentes", "f"}:
            return "fuentes"
        print("Opción inválida. Escribe 1 o 2.")


def sha256_archivo(ruta: Path, bloque: int = 8 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with ruta.open("rb") as archivo:
        while contenido := archivo.read(bloque):
            digest.update(contenido)
    return digest.hexdigest().upper()


def validar_productos_snapshot(data_dir: Path) -> None:
    faltantes = [str(ruta) for ruta in PRODUCTOS_SNAPSHOT if not (data_dir / ruta).exists()]
    if faltantes:
        raise ValueError(f"El snapshot no contiene productos requeridos: {faltantes}")

    agricultura = list((data_dir / "raw/agricultura").glob("agricola_*.csv"))
    if len(agricultura) != 23:
        raise ValueError(f"Se esperaban 23 CSV agrícolas y se encontraron {len(agricultura)}")

    mapbiomas = list((data_dir / "raw/mapbiomas/00").glob("*.tif"))
    if len(mapbiomas) != 24:
        raise ValueError(f"Se esperaban 24 rasters MapBiomas y se encontraron {len(mapbiomas)}")
    firmas_tiff = {b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+"}
    rasters_invalidos = []
    for ruta in mapbiomas:
        with ruta.open("rb") as archivo:
            if archivo.read(4) not in firmas_tiff:
                rasters_invalidos.append(ruta.name)
    if rasters_invalidos:
        raise ValueError(
            "Los siguientes archivos MapBiomas no son TIFF válidos: "
            f"{sorted(rasters_invalidos)}"
        )


def normalizar_mapbiomas_local(data_dir: Path) -> None:
    """Extrae GeoTIFF incluidos en contenedores ZIP de la API MapBiomas."""
    directorio = data_dir / "raw/mapbiomas/00"
    if not directorio.is_dir():
        return
    from datasets.mapbiomas import normalizar_raster_mapbiomas

    for ruta in sorted(directorio.glob("*.tif")):
        normalizar_raster_mapbiomas(ruta)


def datos_locales_completos() -> bool:
    try:
        normalizar_mapbiomas_local(DATA_DIR)
        validar_productos_snapshot(DATA_DIR)
    except (OSError, ValueError):
        return False
    return True


def validar_zip_seguro(ruta_zip: Path) -> None:
    if not zipfile.is_zipfile(ruta_zip):
        raise ValueError("El archivo descargado no es un ZIP válido.")
    with zipfile.ZipFile(ruta_zip) as comprimido:
        for miembro in comprimido.infolist():
            ruta = Path(miembro.filename)
            modo = miembro.external_attr >> 16
            if ruta.is_absolute() or ".." in ruta.parts:
                raise ValueError(f"Ruta insegura en el snapshot: {miembro.filename}")
            if stat.S_ISLNK(modo):
                raise ValueError(f"Enlace simbólico no permitido: {miembro.filename}")


def descargar_snapshot_drive(destino: Path) -> Path:
    try:
        import gdown
    except ImportError as error:
        raise RuntimeError(
            "Falta gdown. Instala las dependencias con: pip install -e ."
        ) from error

    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists() and destino.stat().st_size == DATA_SNAPSHOT_BYTES:
        print("Snapshot completo en caché; se reutilizará y verificará.")
        return destino

    print("Descargando snapshot público desde Google Drive...")
    coincidencia_id = re.search(r"/d/([^/]+)", DATA_SNAPSHOT_URL)
    if coincidencia_id is None:
        raise ValueError("No se pudo extraer el identificador del enlace de Google Drive.")
    resultado = gdown.download(
        id=coincidencia_id.group(1),
        output=str(destino),
        quiet=False,
        resume=True,
    )
    if resultado is None or not destino.exists():
        raise RuntimeError("Google Drive no produjo el archivo esperado.")
    return destino


def restaurar_snapshot_drive() -> None:
    if datos_locales_completos():
        print("data/ ya contiene una ingesta completa; no se descargará el snapshot.")
        return

    archivo = descargar_snapshot_drive(SNAPSHOT_CACHE_PATH)
    if archivo.stat().st_size != DATA_SNAPSHOT_BYTES:
        raise ValueError(
            f"Tamaño incorrecto: {archivo.stat().st_size:,} bytes; "
            f"se esperaban {DATA_SNAPSHOT_BYTES:,}."
        )

    print("Verificando SHA-256 del snapshot...")
    hash_obtenido = sha256_archivo(archivo)
    if hash_obtenido != DATA_SNAPSHOT_SHA256:
        archivo.unlink(missing_ok=True)
        raise ValueError(
            f"SHA-256 incorrecto: {hash_obtenido}; se esperaba {DATA_SNAPSHOT_SHA256}."
        )
    validar_zip_seguro(archivo)

    # Extraer directamente bajo la raíz del proyecto mantiene las rutas por
    # debajo del límite clásico de 260 caracteres de Windows. El ZIP ya fue
    # validado contra traversal y su SHA-256 antes de llegar a este punto.
    print("Extrayendo snapshot verificado...")
    with zipfile.ZipFile(archivo) as comprimido:
        comprimido.extractall(PROJ_ROOT)
    normalizar_mapbiomas_local(DATA_DIR)
    validar_productos_snapshot(DATA_DIR)

    archivo.unlink(missing_ok=True)
    print(f"Snapshot restaurado correctamente en: {DATA_DIR}")


def descargar_fuentes_oficiales() -> None:
    # Los imports se mantienen dentro de esta función para que seleccionar Drive
    # no inicialice clientes ni ejecute lógica de las fuentes oficiales.
    import geopandas as gpd

    from datasets.agricultura import (
        descargar_datos_agricolas,
        descargar_diccionario_agricola,
    )
    from datasets.clima_nasa import descargar_clima_nasa_celdas_mensual
    from datasets.edafologia import descargar_edafologia_inegi
    from datasets.inegi import descargar_series_uso_suelo, obtener_municipios_inegi
    from datasets.mapbiomas import (
        CLAVE_NACIONAL,
        descargar_mapbiomas,
        listar_rasters_mapbiomas,
    )
    from processing.zonas_agricolas_inegi import (
        construir_zonas_agricolas_inegi,
        preparar_puntos_clima_nasa,
    )
    from proyecto_agronomia.config import (
        AGRICULTURA_RAW_DIR,
        ANIOS,
        ANIOS_MAPBIOMAS,
        ANIO_FINAL,
        ANIO_INICIAL,
        INEGI_ZONAS_AGRICOLAS_PATH,
        MAPBIOMAS_RAW_DIR,
    )

    print("Descargando los datos del DGSIAP")
    archivos_agricolas = descargar_datos_agricolas(ANIOS)
    print(f"Archivos agrícolas disponibles: {len(archivos_agricolas)}")
    for anio in ANIOS:
        if not (AGRICULTURA_RAW_DIR / f"agricola_{anio}.csv").exists():
            raise FileNotFoundError(f"Falta agricola_{anio}.csv")

    ruta_diccionario = descargar_diccionario_agricola()
    print(f"Diccionario agrícola: {ruta_diccionario}")

    print("Descargando edafología de INEGI")
    ruta_edafologia = descargar_edafologia_inegi()
    print(f"Directorio edafológico: {ruta_edafologia}")

    print("Descargando MapBiomas")
    descargar_mapbiomas(anios=ANIOS_MAPBIOMAS)
    rasters_mapbiomas = listar_rasters_mapbiomas(
        directorio=MAPBIOMAS_RAW_DIR,
        anios=ANIOS_MAPBIOMAS,
    )[CLAVE_NACIONAL]
    assert set(rasters_mapbiomas) == set(ANIOS_MAPBIOMAS)
    print(
        "MapBiomas completado: "
        f"{len(rasters_mapbiomas)} rasters nacionales "
        f"({min(rasters_mapbiomas)}-{max(rasters_mapbiomas)})."
    )

    print("Descargando las series históricas de Uso del Suelo y Vegetación")
    series_usv = ("III", "IV", "V", "VI", "VII")
    archivos_usv = descargar_series_uso_suelo(series=series_usv, extraer=True)
    faltantes_usv = set(series_usv) - set(archivos_usv)
    if faltantes_usv:
        raise RuntimeError(f"No se localizaron las series INEGI: {sorted(faltantes_usv)}")
    print(f"Uso del suelo INEGI: {len(archivos_usv)} series disponibles.")

    print("Descargando las geometrías municipales de INEGI")
    municipios_inegi = obtener_municipios_inegi()
    print(f"Municipios INEGI disponibles: {len(municipios_inegi):,}")

    print("Preparando los puntos agrícolas INEGI para NASA POWER")
    if INEGI_ZONAS_AGRICOLAS_PATH.exists():
        zonas_agricolas = gpd.read_parquet(INEGI_ZONAS_AGRICOLAS_PATH)
        print(f"Catálogo de puntos reutilizado: {len(zonas_agricolas):,}")
    else:
        zonas_agricolas, _ = construir_zonas_agricolas_inegi(series=series_usv)
        print(f"Catálogo de puntos generado: {len(zonas_agricolas):,}")

    puntos_nasa = preparar_puntos_clima_nasa(zonas_agricolas)
    mapeo_puntos, clima_celdas = descargar_clima_nasa_celdas_mensual(
        puntos=puntos_nasa,
        inicio=ANIO_INICIAL - 1,
        fin=ANIO_FINAL,
        columna_id="punto_id",
    )
    print(
        "NASA POWER completado: "
        f"{len(mapeo_puntos):,} puntos, "
        f"{mapeo_puntos['nasa_celda_id'].nunique():,} celdas y "
        f"{len(clima_celdas):,} registros mensuales."
    )


def main() -> None:
    origen = seleccionar_origen(argumentos().origen)
    if origen in {"auto", "drive"}:
        try:
            restaurar_snapshot_drive()
            return
        except Exception as error:  # fallback deliberado de disponibilidad externa
            logger.exception(f"No se pudo restaurar el snapshot de Drive: {error}")
            print("Drive no estuvo disponible; se usarán las fuentes oficiales.")
    descargar_fuentes_oficiales()


if __name__ == "__main__":
    main()
