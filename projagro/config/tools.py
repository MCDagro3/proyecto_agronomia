"""
    Herramientas disponibles para usar todo el proyecto

"""
from config.parameters import DATA_SOURCES, DATA_LEVELS
from config.preloads import DGSIAP
from bs4 import Tag
from pathlib import Path


# Configuración de Rutas
def datapaths(level: str, source: str, base: Path) -> Path:
    """
        Construye rutas en el proyecto a partir del nivel 
        y la fuente de los datos
    """
    assert level in DATA_LEVELS, "Revisa las etapas del proyecto"
    assert source in DATA_SOURCES, "Revisa tus fuentes"
    path = base / level / source
    path.mkdir(parents = True, exist_ok=True)
    return path



# Configuración de Preloads

def preloads(source: str, name:str, base: Path):
    preload_name = DGSIAP[name]
    preload_path = base / source / preload_name
    return preload_path



# Configuración de Herramientas
def require_tag(tag: Tag | None, description: str) -> Tag:
    if tag is None:
        raise RuntimeError(f"No se encontro {description} en DGSIAP")
    return tag
