"""
    Estructura general del proyecto.

"""
from pathlib import Path
from config.tools import datapaths
from config.parameters import DATA_LEVELS, DATA_SOURCES


# Ruta principal.
ROOT = Path(__file__).parents[2]


# Carpeta de Datos Principal
FOLDER_DATA = ROOT / "data"
FOLDER_DATA.mkdir(exist_ok=True)


# Construcción de carpetas de datos
for level in DATA_LEVELS:
    for source in DATA_SOURCES:
        datapaths(level, source, FOLDER_DATA)

preload_dgsiap = datapaths('preload','DGSIAP', FOLDER_DATA)


