"""Construcción reproducible de puntos agrícolas a partir de cartas INEGI.

Este módulo rescata la intención de ``agrocorrect.ipynb`` sin construir una
matriz completa de distancias. Las capas se normalizan, se reproyectan a un
CRS métrico y se recorren en orden de serie. Una cuadrícula espacial conserva
un punto únicamente cuando no existe otro ya seleccionado dentro de la
distancia mínima configurada.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
import math
from pathlib import Path
import re
import unicodedata

import geopandas as gpd
from loguru import logger
import numpy as np
import pandas as pd
import rasterio

from datasets.mapbiomas import CLASES_AGRICOLAS_MAPBIOMAS

from proyecto_agronomia.config import (
    INEGI_USV_CRS_METRICO,
    INEGI_USV_DISTANCIA_MINIMA_M,
    INEGI_USV_RAW_DIR,
    INEGI_ZONAS_AGRICOLAS_PATH,
)


ORDEN_SERIES = {
    serie: orden
    for orden, serie in enumerate(("I", "II", "III", "IV", "V", "VI", "VII"), 1)
}
COLUMNAS_CLASIFICACION = (
    "AGECOSIS",
    "DESCRIPCIO",
    "DESCRIPCION",
    "TIP_INFO",
    "TIPINFO",
    "TIPO_INFO",
)
COLUMNAS_IDENTIFICADOR = (
    "CODIGO",
    "OBJECTID",
    "CLAVE",
    "CLAVE_CONJ",
    "ID",
)
PATRON_SERIE_RUTA = re.compile(r"serie[_\s-]*([ivx]+)", re.IGNORECASE)


def normalizar_texto(valor: object) -> str:
    """Normaliza texto para comparar esquemas y etiquetas entre series."""
    if pd.isna(valor):
        return ""
    texto = unicodedata.normalize("NFKD", str(valor))
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return " ".join(texto.upper().strip().split())


def _columnas_normalizadas(columnas: Iterable[str]) -> dict[str, str]:
    return {normalizar_texto(columna): columna for columna in columnas}


def _encontrar_columna(columnas: Iterable[str], candidatas: Iterable[str]) -> str | None:
    disponibles = _columnas_normalizadas(columnas)
    for candidata in candidatas:
        if normalizar_texto(candidata) in disponibles:
            return disponibles[normalizar_texto(candidata)]
    return None


def inferir_serie(ruta: str | Path) -> str | None:
    """Infiere el número romano de serie desde la ruta del archivo."""
    coincide = PATRON_SERIE_RUTA.search(str(ruta).replace("\\", "/"))
    return coincide.group(1).upper() if coincide else None


def inferir_tipo_capa(ruta: str | Path) -> str:
    """Distingue capas principales, complementarias y otras."""
    nombre = Path(ruta).stem.lower()
    if nombre.endswith("c"):
        return "complementaria"
    if nombre.endswith("g") or "union" in nombre or "cnal" in nombre:
        return "principal"
    return "otra"


def descubrir_capas_uso_suelo(
    directorio: Path = INEGI_USV_RAW_DIR,
    series: Iterable[str] = ("III", "IV", "V", "VI", "VII"),
    incluir_otras: bool = False,
) -> pd.DataFrame:
    """Inventa las capas principales y complementarias de las series solicitadas.

    Los paquetes incluyen capas auxiliares (``a``, ``d``, ``n``, ``v``, etc.)
    que comparten atributos con la capa de polígonos y duplicarían los
    candidatos. Se excluyen salvo que ``incluir_otras=True``.
    """
    directorio = Path(directorio)
    series_validas = {str(serie).upper() for serie in series}
    registros = []
    for ruta in sorted(directorio.rglob("*.shp")):
        serie = inferir_serie(ruta)
        if serie not in series_validas:
            continue
        tipo_capa = inferir_tipo_capa(ruta)
        if tipo_capa == "otra" and not incluir_otras:
            continue
        registros.append(
            {
                "serie": serie,
                "orden_serie": ORDEN_SERIES.get(serie, 999),
                "tipo_capa": tipo_capa,
                "ruta": ruta,
            }
        )
    if not registros:
        return pd.DataFrame(columns=["serie", "orden_serie", "tipo_capa", "ruta"])
    return (
        pd.DataFrame(registros)
        .sort_values(["orden_serie", "tipo_capa", "ruta"])
        .reset_index(drop=True)
    )


def extraer_puntos_agricolas_capa(
    ruta: str | Path,
    serie: str | None = None,
    crs_metrico: str = INEGI_USV_CRS_METRICO,
) -> gpd.GeoDataFrame:
    """Normaliza una capa y devuelve puntos representativos agrícolas."""
    ruta = Path(ruta)
    capa = gpd.read_file(ruta)
    if capa.crs is None:
        raise ValueError(f"La capa no declara CRS: {ruta}")
    columna_clase = _encontrar_columna(capa.columns, COLUMNAS_CLASIFICACION)
    if columna_clase is None:
        logger.debug(f"Se omite {ruta.name}: no contiene clasificación reconocida.")
        return gpd.GeoDataFrame(
            columns=[
                "serie", "tipo_capa", "archivo_origen", "registro_fuente",
                "codigo_original", "clasificacion_original", "geometry",
            ],
            geometry="geometry",
            crs=crs_metrico,
        )

    clasificacion = capa[columna_clase].map(normalizar_texto)
    agricultura = capa.loc[clasificacion.str.startswith("AGR")].copy()
    if agricultura.empty:
        logger.debug(f"Se omite {ruta.name}: no contiene registros agrícolas.")
        return gpd.GeoDataFrame(
            columns=[
                "serie", "tipo_capa", "archivo_origen", "registro_fuente",
                "codigo_original", "clasificacion_original", "geometry",
            ],
            geometry="geometry",
            crs=crs_metrico,
        )

    columna_id = _encontrar_columna(agricultura.columns, COLUMNAS_IDENTIFICADOR)
    agricultura = agricultura.loc[agricultura.geometry.notna()].copy()
    agricultura = agricultura.loc[~agricultura.geometry.is_empty].copy()
    agricultura.geometry = agricultura.geometry.make_valid()
    agricultura = agricultura.to_crs(crs_metrico)

    es_punto = agricultura.geometry.geom_type.eq("Point")
    puntos = agricultura.geometry.representative_point()
    puntos.loc[es_punto] = agricultura.loc[es_punto].geometry
    serie_final = (serie or inferir_serie(ruta) or "DESCONOCIDA").upper()
    codigos = (
        agricultura[columna_id].astype("string")
        if columna_id is not None
        else pd.Series(pd.NA, index=agricultura.index, dtype="string")
    )
    resultado = gpd.GeoDataFrame(
        {
            "serie": serie_final,
            "orden_serie": ORDEN_SERIES.get(serie_final, 999),
            "tipo_capa": inferir_tipo_capa(ruta),
            "archivo_origen": ruta.name,
            "registro_fuente": agricultura.index.astype("string"),
            "codigo_original": codigos,
            "clasificacion_original": agricultura[columna_clase].astype("string"),
        },
        geometry=puntos,
        crs=crs_metrico,
    ).reset_index(drop=True)
    return resultado


def seleccionar_puntos_separados(
    candidatos: gpd.GeoDataFrame,
    distancia_minima_m: float = INEGI_USV_DISTANCIA_MINIMA_M,
) -> gpd.GeoDataFrame:
    """Incorpora capas sucesivas mediante una cuadrícula espacial incremental.

    Se conserva completa la primera capa principal. En cada lote posterior se
    aceptan los puntos sin un vecino a la distancia mínima o menos entre las
    capas ya incorporadas. Los candidatos del mismo lote no se comparan entre
    sí, reproduciendo la semántica de ``agrocorrect.ipynb`` sin construir su
    matriz cuadrática. Primero se procesan todas las capas principales y al
    final las complementarias.
    """
    if distancia_minima_m <= 0:
        raise ValueError("distancia_minima_m debe ser positiva.")
    if candidatos.crs is None or not candidatos.crs.is_projected:
        raise ValueError("Los candidatos deben usar un CRS proyectado en metros.")
    if not candidatos.geometry.geom_type.eq("Point").all():
        raise ValueError("Todos los candidatos deben ser geometrías Point.")

    prioridad_tipo = {"principal": 0, "complementaria": 1, "otra": 2}
    datos = candidatos.copy()
    datos["_prioridad_tipo"] = datos["tipo_capa"].map(prioridad_tipo).fillna(9)
    datos = datos.sort_values(
        ["_prioridad_tipo", "orden_serie", "archivo_origen", "registro_fuente"],
        kind="stable",
    ).reset_index(drop=True)

    celdas: dict[tuple[int, int], list[tuple[float, float]]] = defaultdict(list)
    indices_seleccionados: list[int] = []
    orden_lote_por_indice: dict[int, int] = {}
    distancia_cuadrada = float(distancia_minima_m) ** 2
    claves_lote = ["_prioridad_tipo", "orden_serie", "archivo_origen"]
    for orden_lote, (_, lote) in enumerate(datos.groupby(claves_lote, sort=False), 1):
        aceptados_lote: list[tuple[int, float, float, tuple[int, int]]] = []
        for indice, geometria in lote.geometry.items():
            x, y = float(geometria.x), float(geometria.y)
            celda = (
                math.floor(x / distancia_minima_m),
                math.floor(y / distancia_minima_m),
            )
            demasiado_cerca = False
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    vecinos = celdas.get((celda[0] + dx, celda[1] + dy), ())
                    if any(
                        (x - x_previo) ** 2 + (y - y_previo) ** 2
                        <= distancia_cuadrada
                        for x_previo, y_previo in vecinos
                    ):
                        demasiado_cerca = True
                        break
                if demasiado_cerca:
                    break
            if not demasiado_cerca:
                aceptados_lote.append((indice, x, y, celda))

        # El lote se incorpora después de evaluarlo completo: sus puntos no se
        # bloquean entre sí, igual que las columnas de la matriz original.
        for indice, x, y, celda in aceptados_lote:
            indices_seleccionados.append(indice)
            orden_lote_por_indice[indice] = orden_lote
            celdas[celda].append((x, y))

    seleccion = datos.iloc[indices_seleccionados].copy()
    seleccion = seleccion.drop(columns="_prioridad_tipo").reset_index(drop=True)
    seleccion.insert(0, "punto_id", [f"INEGI-USV-{i:06d}" for i in range(1, len(seleccion) + 1)])
    seleccion["lote_orden"] = [orden_lote_por_indice[indice] for indice in indices_seleccionados]
    seleccion["distancia_minima_m"] = float(distancia_minima_m)
    return seleccion


def construir_zonas_agricolas_inegi(
    directorio: Path = INEGI_USV_RAW_DIR,
    ruta_salida: Path = INEGI_ZONAS_AGRICOLAS_PATH,
    series: Iterable[str] = ("III", "IV", "V", "VI", "VII"),
    distancia_minima_m: float = INEGI_USV_DISTANCIA_MINIMA_M,
) -> tuple[gpd.GeoDataFrame, pd.DataFrame]:
    """Procesa todas las capas disponibles y guarda el catálogo GeoParquet."""
    inventario = descubrir_capas_uso_suelo(directorio=directorio, series=series)
    if inventario.empty:
        raise FileNotFoundError(
            f"No se encontraron SHP extraídos de las series solicitadas en {directorio}."
        )

    lotes: list[gpd.GeoDataFrame] = []
    resumen_capas: list[dict] = []
    for fila in inventario.itertuples(index=False):
        puntos = extraer_puntos_agricolas_capa(fila.ruta, serie=fila.serie)
        resumen_capas.append(
            {
                "serie": fila.serie,
                "tipo_capa": fila.tipo_capa,
                "archivo_origen": Path(fila.ruta).name,
                "puntos_agricolas": len(puntos),
            }
        )
        if not puntos.empty:
            lotes.append(puntos)
    if not lotes:
        raise ValueError("Las capas encontradas no produjeron puntos agrícolas.")

    candidatos = gpd.GeoDataFrame(
        pd.concat(lotes, ignore_index=True),
        geometry="geometry",
        crs=INEGI_USV_CRS_METRICO,
    )
    seleccion = seleccionar_puntos_separados(
        candidatos,
        distancia_minima_m=distancia_minima_m,
    )
    if seleccion["punto_id"].duplicated().any():
        raise AssertionError("Se generaron identificadores de punto duplicados.")
    if seleccion.geometry.is_empty.any() or seleccion.geometry.isna().any():
        raise AssertionError("La selección contiene geometrías vacías o nulas.")

    ruta_salida = Path(ruta_salida)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    seleccion.to_parquet(ruta_salida, index=False)
    resumen = pd.DataFrame(resumen_capas)
    logger.success(
        f"Zonas agrícolas INEGI: {len(seleccion):,} de {len(candidatos):,} "
        f"puntos guardados en {ruta_salida}."
    )
    return seleccion, resumen


def comparar_con_mapbiomas(
    puntos: gpd.GeoDataFrame,
    ruta_raster: str | Path,
    clases_agricolas: Iterable[int] = tuple(CLASES_AGRICOLAS_MAPBIOMAS),
) -> tuple[gpd.GeoDataFrame, pd.DataFrame]:
    """Muestrea un raster MapBiomas y mide coincidencia con los puntos INEGI.

    La comparación es una auditoría espacial. No asigna automáticamente un
    año a cada serie INEGI: el año del raster debe elegirse explícitamente en
    la notebook y queda registrado en la tabla devuelta.
    """
    ruta_raster = Path(ruta_raster)
    if not ruta_raster.is_file():
        raise FileNotFoundError(f"No se encontró el raster MapBiomas: {ruta_raster}")
    if puntos.crs is None:
        raise ValueError("Los puntos INEGI no declaran CRS.")
    clases = {int(valor) for valor in clases_agricolas}
    with rasterio.open(ruta_raster) as raster:
        if raster.crs is None:
            raise ValueError(f"El raster no declara CRS: {ruta_raster}")
        puntos_raster = puntos.to_crs(raster.crs)
        coordenadas = zip(puntos_raster.geometry.x, puntos_raster.geometry.y)
        valores = []
        for muestra in raster.sample(coordenadas, masked=True):
            valor = muestra[0]
            valores.append(pd.NA if np.ma.is_masked(valor) else int(valor))

    resultado = puntos.copy()
    resultado["clase_mapbiomas"] = pd.array(valores, dtype="Int16")
    resultado["coincide_mapbiomas"] = resultado["clase_mapbiomas"].isin(clases)
    resultado["raster_mapbiomas"] = ruta_raster.name
    resumen = (
        resultado.assign(
            estado=lambda datos: datos["coincide_mapbiomas"].map(
                {True: "agrícola", False: "otra cobertura"}
            ).mask(datos["clase_mapbiomas"].isna(), "sin dato")
        )
        .groupby(["serie", "estado"], as_index=False, observed=True)
        .agg(puntos=("punto_id", "size"))
    )
    resumen["porcentaje_serie"] = (
        100 * resumen["puntos"] / resumen.groupby("serie")["puntos"].transform("sum")
    )
    return resultado, resumen


def preparar_puntos_clima_nasa(puntos: gpd.GeoDataFrame) -> pd.DataFrame:
    """Convierte el catálogo INEGI a coordenadas WGS84 para NASA POWER."""
    requeridas = {
        "punto_id", "serie", "tipo_capa", "archivo_origen", "geometry",
    }
    faltantes = requeridas - set(puntos.columns)
    if faltantes:
        raise KeyError(f"Faltan columnas en el catálogo INEGI: {sorted(faltantes)}")
    if puntos.crs is None:
        raise ValueError("El catálogo de puntos INEGI no declara CRS.")
    coordenadas = puntos.to_crs(4326)
    resultado = coordenadas[
        ["punto_id", "serie", "tipo_capa", "archivo_origen"]
    ].copy()
    resultado["Latitud"] = coordenadas.geometry.y.astype("float64")
    resultado["Longitud"] = coordenadas.geometry.x.astype("float64")
    if resultado["punto_id"].duplicated().any():
        raise ValueError("punto_id debe ser único.")
    if not resultado["Latitud"].between(-90, 90).all():
        raise ValueError("Se encontraron latitudes fuera de [-90, 90].")
    if not resultado["Longitud"].between(-180, 180).all():
        raise ValueError("Se encontraron longitudes fuera de [-180, 180].")
    return resultado.reset_index(drop=True)

