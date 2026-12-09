"""
    Ejecución del Proyecto Agronomía de forma directa.

"""

# Configuración Inicial
from config.tools import preloads
from config.structure import FOLDER_DATA
from datasources.dgsiap import scraper
import json



print(f"Carpeta donde se almacenaran los datos {FOLDER_DATA}")

print(f"Comenzaremos la descarga de los datos")
print(f"Fuente: DGSIAP")

if not preloads("DGSIAP", "tree", FOLDER_DATA).exists():
    print(f"Lanzando Scraper")
    try:
        scraper()
    except Exception as e:
        print(e)

dgsiap_tree = preloads("DGSIAP", "tree", FOLDER_DATA)
with open(dgsiap_tree, "r") as dgsiap:
    prodagro = json.load(dgsiap)

print(prodagro)