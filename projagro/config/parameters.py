"""
    Parámetros de Configuración de Proyecto Agronomia

"""
# Datos del Proyecto
DATA_SOURCES = ["DGSIAP",
                "INEGI",
                "MAPBIOMAS",
                "NASA"]

DATA_LEVELS = ["pure",
               "raw",
               "format",
               "quality",
               "tidy",
               "visuals",
               "preload"]

# Request. Configuración

TIMEOUT = 300

# Configuración DGSIAP 

DGSIAP_SECTOR = "Agrícola"