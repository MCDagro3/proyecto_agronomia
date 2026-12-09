# Proyecto Agronomía

<a target="_blank" href="https://cookiecutter-data-science.drivendata.org/">
    <img src="https://img.shields.io/badge/CCDS-Project%20template-328F97?logo=cookiecutter" />
</a>

Proyecto de ciencia de datos para el análisis de factores agrícolas,
geográficos y climáticos asociados con el éxito de la producción
agrícola en los municipios de México durante el periodo **2003–2025**.

El proyecto utiliza la estructura de **Cookiecutter Data Science v2**
para mantener separadas las etapas de los datos

* Ingesta.
* Preprocesamiento.
* Calidad de Datos.
* Limpieza.
* Procesamiento.
* Visualización.

---

# Motivación 

México, según el DGSIAP, es el décimo productor agrícola a nivel mundial. Sin embargo, resulta curioso como paises como paises como Indonesia, Pakistan y Nigeria, siendo más pequeños, producen mayor cantidad. Considerando que Nigeria produce $30\%$ más que México siendo $50\%$ más pequeño motiva investigar si México tiene posibilidad a aumentar.

Considerando lo anterior, en este analisis responderemos el siguiente cuestionamiento.

Pregunta de investigación

> ¿Es posible aumentar la producción agricola anual aprovechando mejor la distribución de los cultivos?


Como variable inicial para representar el resultado de la producción
agrícola se considera la proporción de superficie sembrada que logra
ser cosechada:

$$
TasaCosecha =
\frac{Cosechada}{Sembrada}
$$

Esta definición podrá complementarse con otras variables durante las
etapas posteriores de análisis y modelado.

---

## Periodo de estudio

El proyecto utiliza información correspondiente al periodo:

**2003–2025**

Esto representa un total de **23 años**.

---

# Fuentes de datos

El proyecto integra dos fuentes principales de información y una fuente
geográfica auxiliar.

## 1. Datos agrícolas — Secretaría de Agricultura / DGSIAP

Los datos agrícolas provienen de los datos abiertos de la
**Dirección General del Servicio de Información Agroalimentaria y
Pesquera (DGSIAP)** de la Secretaría de Agricultura.

Se utiliza un archivo para cada año del periodo 2003–2025.

Los archivos originales se almacenan en:

```{text}
data/raw/agricultura/
```

con una estructura como:

```{text}
agricola_2003.csv
agricola_2004.csv
...
agricola_2025.csv
```

Entre las principales variables disponibles se encuentran:

- año;
- estado;
- municipio;
- distrito de desarrollo rural;
- CADER;
- cultivo;
- ciclo productivo;
- modalidad de producción;
- unidad de medida;
- superficie sembrada;
- superficie cosechada;
- superficie siniestrada;
- volumen de producción;
- rendimiento;
- precio medio rural;
- valor de producción.

El esquema de los archivos presenta algunos cambios históricos que son
normalizados durante el procesamiento. Entre ellos:

```text
Nomcultivo Sin Um → Nomcultivo
Precio            → Preciomediorural
```

Los archivos originales almacenados en `data/raw/` no son modificados.

---

## 2. Datos climáticos — NASA POWER

El proyecto utiliza **NASA POWER** como fuente climática aprobada para el
dataset analítico. Se consultan datos diarios de:

- temperatura media a 2 metros (`T2M`), en grados Celsius;
- precipitación corregida (`PRECTOTCORR`), en milímetros por día.

La cobertura climática comienza en **2002**, un año antes que los datos
agrícolas. Esto permite construir correctamente el ciclo Otoño–Invierno de
2003 utilizando octubre–diciembre de 2002 y enero–marzo de 2003.

### Estrategia de descarga

NASA POWER trabaja con una cuadrícula meteorológica. El proyecto selecciona
**26,054 puntos** dentro de zonas agrícolas históricas de INEGI y los agrupa
en **634 celdas NASA POWER** para evitar solicitudes repetidas sobre la misma
información climática.

Los resultados diarios se conservan como JSON en:

```text
data/raw/clima_nasa/
```

Estos archivos funcionan como caché reanudable:

- un JSON completo no se vuelve a descargar;
- una interrupción de Internet no obliga a reiniciar todo el proceso;
- la escritura se realiza primero en un archivo temporal;
- el archivo definitivo aparece únicamente después de terminar la respuesta.

La descarga utiliza reintentos con espera progresiva para errores temporales
de conexión, límites de solicitudes y respuestas HTTP recuperables.

### Dataset climático mensual

Los datos diarios se agregan por celda NASA POWER, año y mes. Para cada mes se
calcula:

```text
temperatura_media_mes_c = promedio de T2M
precipitacion_mes_mm     = suma de PRECTOTCORR
```

Un valor mensual solamente se acepta cuando están disponibles todos los días
esperados del mes. También se conservan `dias_esperados`,
`dias_temperatura` y `dias_precipitacion` para comprobar la cobertura.

El producto climático analítico base es:

```text
data/processed/clima_nasa/zonas_agricolas_inegi/clima_celdas_mensual_2002_2025.parquet
```

Su llave única es:

```text
nasa_celda_id + anio + mes
```

El número de registros depende de las celdas NASA ocupadas por los puntos
agrícolas: `celdas × 24 años × 12 meses`. El mapeo
`punto_id → nasa_celda_id` se conserva por separado para evitar duplicación.

El dataset mensual se mantiene independiente porque permite construir sin una
nueva descarga:

- trimestres calendario;
- estaciones meteorológicas;
- ventanas móviles;
- periodos de siembra, floración o cosecha;
- agregaciones específicas por cultivo;
- ciclos Otoño–Invierno, Primavera–Verano y Perennes.

El antiguo consolidado anual puede conservarse como producto derivado, pero
el archivo mensual es la fuente climática procesada de mayor granularidad.

### Ejecución del flujo climático

1. Abrir `notebooks/descarga_clima_nasa.ipynb`.
2. Haber generado los puntos con `preparacion_zonas_agricolas_inegi.ipynb`.
3. Ejecutar o reanudar con `EJECUTAR_DESCARGA_CLIMA = True`.
4. Validar las 12 observaciones mensuales por celda y año.
5. Cambiar la bandera a `False` cuando solo se quieran cargar los Parquet.
6. Ejecutar `notebooks/integracion_datasets.ipynb`.

La integración no une directamente las 12 filas mensuales con cada registro
agrícola, porque eso multiplicaría las observaciones. Primero transforma los
meses a columnas y después calcula temperatura media y precipitación acumulada
para el ciclo productivo correspondiente.

---

## 3. Información geográfica auxiliar — INEGI

Para relacionar los municipios agrícolas con la información climática
se utilizan geometrías municipales obtenidas del
**Instituto Nacional de Estadística y Geografía (INEGI)**.

A partir de estas geometrías se relacionan los puntos ubicados en zonas
agrícolas con cada municipio. El catálogo municipal se almacena en:

```text
data/interim/inegi/municipios_mexico_inegi.geojson
```

Se identificaron:

- **2,478 municipios** en la información geográfica de INEGI;
- **2,452 municipios** presentes en los datos agrícolas de 2003–2025;
- **0 municipios agrícolas sin clima** después de la integración.

La integración climática cubre los **2,478 municipios** disponibles en la
capa nacional: 2,106 contienen puntos agrícolas seleccionados y los 372
restantes reciben la celda del punto agrícola más cercano. Cuando un municipio
tiene varias celdas agrícolas, sus observaciones se agregan a escala municipal.

---

## Zonas agrícolas históricas — INEGI

Como fuente complementaria, el proyecto procesa las series nacionales de Uso
del Suelo y Vegetación de INEGI. Los polígonos y puntos clasificados como
agrícolas se normalizan, reproyectan a un CRS métrico y se convierten en un
catálogo trazable de puntos representativos separados por al menos 9 km.

La descarga se reutiliza desde `src/datasets/inegi.py` y el procesamiento
espacial se encuentra en:

```text
src/processing/zonas_agricolas_inegi.py
```

La ejecución y auditoría se realizan en:

```text
notebooks/preparacion_zonas_agricolas_inegi.ipynb
```

El producto principal es:

```text
data/interim/inegi/uso_suelo_vegetacion/zonas_agricolas_inegi.parquet
```

Esta capa no sustituye MapBiomas: funciona como evidencia cartográfica
independiente para auditar la coincidencia espacial de sus clases agrícolas.

Los puntos también pueden utilizarse como malla climática agrícola mediante:

```text
notebooks/descarga_clima_nasa.ipynb
```

Para evitar duplicar el mismo clima en puntos cercanos, se generan dos tablas
normalizadas:

```text
data/interim/inegi/uso_suelo_vegetacion/puntos_inegi_celdas_nasa.parquet
data/processed/clima_nasa/zonas_agricolas_inegi/clima_celdas_mensual_2002_2025.parquet
```

La primera relaciona cada `punto_id` con una celda NASA POWER; la segunda
contiene temperatura y precipitación mensual por celda, año y mes.

---

# Integración de las fuentes

El flujo general de datos del proyecto es:

```text
Secretaría de Agricultura
        |
        |  datos agrícolas 2003–2025
        v
Registros agrícolas
        |
        | Idestado + Idmunicipio + Anio
        |
        +--------------------------------+
                                         |
INEGI                                    |
Geometrías municipales                   |
        |                                |
        v                                |
Coordenadas representativas              |
        |                                |
        v                                |
NASA POWER                               |
Datos diarios 2002–2025                  |
        |                                |
        v                                |
Agregación municipio-año-mes             |
        |                                |
        +--------------------------------+
                     |
                     v
       Ventanas según ciclo productivo
                     |
                     v
          Dataset analítico integrado
                     |
                     v
              data/processed/
```

La tabla mensual utiliza la llave:

```text
cvegeo + anio + mes
```

Antes de la integración, los meses se convierten a características y se
construyen ventanas climáticas coherentes con `Nomcicloproductivo`:

- Otoño–Invierno: octubre–diciembre anterior y enero–marzo actual;
- Primavera–Verano: abril–septiembre actual;
- Perennes: enero–diciembre actual.

La unión final usa `cvegeo`, `Anio` y el ciclo productivo, con validación
`many_to_one`. Las observaciones agrícolas conservan además cultivo,
modalidad, superficies y variables de producción.

---

# Procesamiento agrícola

Los archivos agrícolas históricos presentan diferencias de esquema y
formato entre distintos años.

El pipeline implementado en `proyecto_agronomia/features.py` realiza:

1. lectura de los archivos originales;
2. normalización de nombres de columnas;
3. conversión de variables cuantitativas;
4. integración de los 23 archivos anuales;
5. generación de variables derivadas;
6. creación de indicadores de calidad.

El conjunto histórico construido contiene:

- **825,089 observaciones**;
- **23 años**;
- periodo **2003–2025**.

El dataset agrícola procesado se almacena en:

```text
data/processed/agricultura_features.csv
```

---

# Variable `TasaCosecha`

La primera variable derivada utilizada para representar el resultado
agrícola es:

\[
TasaCosecha =
\frac{Cosechada}{Sembrada}
\]

Cuando `Sembrada = 0`, el valor de `TasaCosecha` se conserva como
faltante para evitar una división indefinida.

No se corrigen ni eliminan automáticamente las observaciones
potencialmente inconsistentes.

En su lugar se generan los indicadores:

```text
FlagSembradaCero
FlagCosechadaMayorSembrada
FlagBalanceSuperficie
```

Esto permite conservar los datos originales y tomar posteriormente
decisiones explícitas durante el análisis o modelado.

---

# Reglas de calidad

Durante el procesamiento se verifican, entre otros aspectos:

- archivos y años disponibles;
- duplicados;
- valores faltantes;
- valores negativos;
- consistencia de identificadores geográficos;
- disponibilidad de coordenadas;
- cobertura temporal;
- tipos de las variables numéricas;
- número esperado de años por municipio;
- superficie cosechada mayor que superficie sembrada;
- balance entre superficie sembrada, cosechada y siniestrada;
- compatibilidad de unidades antes de realizar agregaciones.

Los valores faltantes no son eliminados automáticamente.

Asimismo, el volumen de producción no debe agregarse
indiscriminadamente entre observaciones que utilicen unidades de medida
incompatibles.

---

# Notebooks

Las notebooks funcionan como interfaces reproducibles del pipeline.

La lógica principal no se duplica dentro de ellas; las operaciones de
adquisición y transformación se importan desde el paquete
`proyecto_agronomia`.

Entre las notebooks de adquisición se encuentran:

```text
notebooks/
├── descarga_agricola.ipynb
├── descarga_clima_nasa.ipynb
└── preparacion_zonas_agricolas_inegi.ipynb
```

`descarga_agricola.ipynb` documenta:

```text
Descarga
   ↓
Normalización
   ↓
Histórico 2003–2025
   ↓
Variables derivadas
   ↓
Validación
```

`descarga_clima_nasa.ipynb` documenta:

```text
Zonas agrícolas históricas de INEGI
        ↓
Puntos agrícolas
        ↓
Agrupación por celda NASA POWER
        ↓
JSON diarios reanudables
        ↓
Agregación mensual 2002–2025
        ↓
Validación municipio-año-mes
```

La lógica reutilizable se encuentra en:

```text
src/datasets/clima_nasa.py
```

La integración posterior se ejecuta en:

```text
notebooks/integracion_datasets.ipynb
```

---

# Reproducibilidad

## Preparar el entorno

Clona el repositorio y entra en su directorio:

```bash
git clone https://github.com/MCDagro3/proyecto_agronomia.git
cd proyecto_agronomia
```

El proyecto utiliza **uv** para resolver las dependencias, mantener
`uv.lock` y crear el entorno virtual `.venv`. Desde la raíz ejecuta:

```bash
uv sync
```

No es necesario activar manualmente `.venv` cuando los comandos se ejecutan
con `uv run`. En VS Code se puede seleccionar `.venv` como kernel de Jupyter.

## Ejecutar la ingesta

La entrada principal es `src/agro/ingesta.py`. Sin argumentos muestra un menú
para elegir entre el snapshot público o las fuentes oficiales:

```bash
uv run python src/agro/ingesta.py
```

Los orígenes disponibles son:

1. **Google Drive:** descarga y restaura un snapshot reproducible de `data/`.
   Es la alternativa recomendada para reproducir la entrega sin esperar las
   descargas oficiales completas.
2. **Fuentes oficiales:** obtiene los datos de DGSIAP, INEGI, MapBiomas y
   NASA POWER. Puede tardar varias horas.

Para seleccionar el origen sin utilizar el menú:

```bash
uv run python src/agro/ingesta.py --origen drive
uv run python src/agro/ingesta.py --origen fuentes
uv run python src/agro/ingesta.py --origen auto
```

`auto` intenta primero Drive y, si no está disponible, continúa con las
fuentes oficiales. La ingesta es reanudable: reutiliza productos completos y
omite descargas que ya existen.

El snapshot se acepta solamente si:

- coincide con el tamaño y SHA-256 publicados en la configuración;
- contiene los 23 CSV agrícolas de 2003–2025;
- contiene los 24 rasters MapBiomas de 2002–2025;
- contiene las geometrías municipales y los puntos agrícolas INEGI;
- contiene el mapeo entre puntos agrícolas y celdas NASA POWER;
- contiene el clima mensual de 2002–2025.

Los archivos MapBiomas entregados por su API se normalizan automáticamente:
si la respuesta es un ZIP, la ingesta extrae y valida el GeoTIFF interno.

Una restauración correcta termina con un mensaje semejante a:

```text
Snapshot restaurado correctamente en: <repositorio>/data
```

Validación rápida de los productos principales en PowerShell:

```powershell
Test-Path .\data\interim\inegi\municipios_mexico_inegi.geojson
(Get-ChildItem .\data\raw\agricultura -Filter "agricola_*.csv").Count
(Get-ChildItem .\data\raw\mapbiomas\00 -Filter "*.tif").Count
```

Los resultados esperados son `True`, `23` y `24`, respectivamente.

## Orden de ejecución de las notebooks

Después de completar la ingesta, abre Jupyter con:

```bash
uv run jupyter lab
```

Ejecuta las notebooks principales en este orden:

1. **`integracion_datasets.ipynb`**: integra agricultura, clima y suelo; crea
   los datasets finales y el historial de rendimiento sin fuga temporal.
2. **`calidad_datos.ipynb`**: audita integridad, cobertura, valores faltantes
   y reglas de negocio del dataset histórico.
3. **`eda_inicial.ipynb`**: explora clima, suelo, producción y condiciones
   preferidas por cultivo.
4. **`analisis_exploratorio.ipynb`**: genera las tablas, mapas, animaciones y
   figuras principales del análisis.
5. **`preparacion_modelado.ipynb`**: crea
   `data/processed/agricultura_modelado_2003_2025.csv`.
6. **`entrenamiento_cultivos_principales.ipynb`**: entrena y guarda los
   modelos de rendimiento en `models/rendimiento/`.
7. **`redistribucion_cultivos.ipynb`**: construye los escenarios de
   intercambio y redistribución entre cultivos modelados.
8. **`respuestas_preguntas_investigacion.ipynb`**: reúne los resultados del
   EDA y de los escenarios para responder las preguntas del proyecto.

El flujo resumido es:

```text
ingesta.py
    ↓
integracion_datasets
    ↓
calidad_datos
    ↓
eda_inicial → analisis_exploratorio
    ↓
preparacion_modelado
    ↓
entrenamiento_cultivos_principales
    ↓
redistribucion_cultivos
    ↓
respuestas_preguntas_investigacion
```

En `integracion_datasets.ipynb` pueden mantenerse estas banderas en `False`:

```python
RECALCULAR_EDAFOLOGIA_MUNICIPAL = False
RECALCULAR_EDAFOLOGIA_MASCARA = False
```

Si las cachés no existen, la notebook las genera; si existen y son vigentes,
las reutiliza.

### Notebooks opcionales de adquisición y auditoría

Al usar el snapshot de Drive no es necesario ejecutar las notebooks de
descarga. Se conservan para reproducir o auditar cada fuente por separado:

- `descarga_agricola.ipynb`;
- `descargar_inegi.ipynb`;
- `descarga_edafologia.ipynb`;
- `descarga_mapbiomas.ipynb`;
- `preparacion_zonas_agricolas_inegi.ipynb`;
- `descarga_clima_nasa.ipynb`.

`preparacion_zonas_agricolas_inegi.ipynb` es la notebook canónica para
reconstruir y visualizar la selección espacial de puntos. `agrocorrect.ipynb`
se conserva como auditoría del método histórico rescatado y del vínculo entre
los 26,054 puntos agrícolas y las celdas NASA POWER.


# Objetivo de modelado

Una etapa posterior utilizará técnicas estadísticas y de aprendizaje
automático para estudiar la relación entre las características
agrícolas y climáticas y los resultados de producción.

Una variable objetivo candidata es:

```text
TasaCosecha = Cosechada / Sembrada
```

Entre las posibles variables explicativas se encuentran:

- cultivo;
- año;
- ciclo productivo;
- modalidad;
- municipio;
- estado;
- temperatura;
- precipitación;
- evapotranspiración;
- otras variables derivadas durante el análisis exploratorio.

La selección definitiva de variables y modelos se realizará después de
completar la integración, el análisis exploratorio y la evaluación de
posibles problemas de fuga de información.


# Project Organization

```text
├── README.md               <- Documentación y guía reproducible
├── pyproject.toml          <- Dependencias y configuración del proyecto
├── uv.lock                 <- Versiones exactas resueltas por uv
│
├── data/
│   ├── raw/                <- Descargas originales
│   ├── interim/            <- Productos espaciales intermedios
│   └── processed/          <- Datasets analíticos y de modelado
│   │   ├── agricultura_clima_2003_2025.csv
│   │   ├── agricultura_clima_edafologia_historial_2003_2025.csv
│   │   └── agricultura_modelado_2003_2025.csv
│
├── docs/                   <- Preguntas y documentación metodológica
├── models/                 <- Modelos entrenados y metadatos
│
├── notebooks/              <- Descarga, integración, EDA y modelado
├── references/             <- Diccionarios y referencias de las fuentes
├── reports/                <- Figuras, narrativa web y productos finales
│
└── src/
    ├── agro/                <- Punto de entrada de la ingesta
    ├── datasets/            <- Adquisición programática de las fuentes
    ├── processing/          <- Integración y creación de características
    ├── modeling/            <- Entrenamiento y redistribución
    └── proyecto_agronomia/  <- Configuración, utilidades y visualizaciones
```



## Licencia

Este proyecto se distribuye bajo la licencia incluida en
[`LICENSE`](LICENSE).
