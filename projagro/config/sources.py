"""
    Enlaces hacia las fuentes de Datos

"""
from config.parameters import DGSIAP_SECTOR

# Dirección General del Sistema de Información Agroalimentaria y Pecuaria.


DGSIAP = {
    "ref": "https://nube.agricultura.gob.mx/datosAbiertos/Agricola.php",
}

if DGSIAP_SECTOR == "Pecuaria":
    DGSIAP['ref'] = "https://nube.agricultura.gob.mx/datosAbiertos/Pecuaria.php"

dgsiap_blocks = DGSIAP["ref"].split("/")
# Obtención del url para la descarga de los archivos.
DGSIAP['api'] = f"{dgsiap_blocks[0]}//{dgsiap_blocks[2]}"




# Mapa de México
INEGI_MEXICO_REF = "https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/marcogeo/794551163061/mg_2025_integrado.zip"

# Conjunto de datos de Edafologia.
INEGI_EDAF_REF = "https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/"

cnaf2004 = INEGI_EDAF_REF + "perfil/1_250_000/702825266691_s.zip"
cnie2024 = INEGI_EDAF_REF + "tematicas/Edafologia_hist/1_250_000/serie%20III/794551118313_s.zip"
cdps2013 = INEGI_EDAF_REF + "perfil/cont_nacio/1_250_000/702825266707_s.zip"
cdve2024 = INEGI_EDAF_REF + "tematicas/Edafologia_hist/1_250_000/serie%20II/794551131916_s.zip"
cder2014 = INEGI_EDAF_REF + "erosion/702825004223_s.zip"


EDAF_API = [cnaf2004, cdps2013, cder2014, cnie2024, cdve2024]

# Conjunto de datos de Uso de Suelo.

INEGI_USO_REF = "https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/tematicas/uso_suelo/"

s1992 = INEGI_USO_REF + "1_250_000/serie_I/702825007020_s.zip"
s2001 = INEGI_USO_REF + "1_250_000/serie_II/702825007021_s.zip"
s2005 = INEGI_USO_REF + "1_250_000/serie_III/702825007022_s.zip"
s2009 = INEGI_USO_REF + "1_250_000/serie_IV/702825007023_s.zip"
s2013 = INEGI_USO_REF + "1_250_000/serie_V/702825007024_s.zip"
su2016 = INEGI_USO_REF + "889463173359_s.zip"
s2017 = INEGI_USO_REF + "1_250_000/serie_VI/889463598459_s.zip"
s2018 = INEGI_USO_REF + "1_250_000/serie_VII/889463842781_s.zip"
su2026 = INEGI_USO_REF + "794551207529_s.zip"
USOV_API = [s1992, s2001, s2005, s2009, s2013, su2016, s2017, s2018, su2026]


# Acceso a la API de MAPBIOMAS 
MAPBIOMAS_API = "https://prd.plataforma.mapbiomas.org/api/v1/mexico"


# Acceso a la API de NASA POWER
NASA_POWER_API = "https://power.larc.nasa.gov/api/temporal/daily/point"