"""Descarga reproducible de las fuentes externas del proyecto."""

import geopandas as gpd

from proyecto_agronomia.config import (
    AGRICULTURA_RAW_DIR,
    ANIOS,
    ANIOS_MAPBIOMAS,
    ANIO_FINAL,
    ANIO_INICIAL,
    INEGI_ZONAS_AGRICOLAS_PATH,
    MAPBIOMAS_RAW_DIR,
)
from datasets.agricultura import (
    descargar_datos_agricolas,
    descargar_diccionario_agricola,
)
from datasets.clima_nasa import descargar_clima_nasa_celdas_mensual
from datasets.edafologia import descargar_edafologia_inegi
from datasets.inegi import descargar_series_uso_suelo
from datasets.mapbiomas import (
    CLAVE_NACIONAL,
    descargar_mapbiomas,
    listar_rasters_mapbiomas,
)
from processing.zonas_agricolas_inegi import (
    construir_zonas_agricolas_inegi,
    preparar_puntos_clima_nasa,
)


if __name__ == "__main__":
    # DGSIAP: producción agrícola.
    print("Descargando los datos del DGSIAP")
    archivos_agricolas = descargar_datos_agricolas(ANIOS)
    print(f"Archivos agrícolas disponibles: {len(archivos_agricolas)}")
    for anio in ANIOS:
        if not (AGRICULTURA_RAW_DIR / f"agricola_{anio}.csv").exists():
            raise FileNotFoundError(f"Falta agricola_{anio}.csv")

    ruta_diccionario = descargar_diccionario_agricola()
    print(f"Diccionario agrícola: {ruta_diccionario}")

    # Edafología INEGI.
    print("Descargando edafología de INEGI")
    ruta_edafologia = descargar_edafologia_inegi()
    print(f"Directorio edafológico: {ruta_edafologia}")

    # MapBiomas. Incluye 2002 porque la máscara del año t usa t-1, t y t+1.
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

    # INEGI: cartas históricas de Uso del Suelo y Vegetación.
    print("Descargando las series históricas de Uso del Suelo y Vegetación")
    series_usv = ("III", "IV", "V", "VI", "VII")
    archivos_usv = descargar_series_uso_suelo(series=series_usv, extraer=True)
    faltantes_usv = set(series_usv) - set(archivos_usv)
    if faltantes_usv:
        raise RuntimeError(
            f"No se localizaron las series INEGI: {sorted(faltantes_usv)}"
        )
    print(f"Uso del suelo INEGI: {len(archivos_usv)} series disponibles.")

    # NASA POWER: una serie mensual por celda de los puntos agrícolas INEGI.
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
