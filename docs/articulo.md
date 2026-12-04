# Produciendo más por México.

México tiene el décimo lugar de producción agrícola a nivel internacional. La producción anual parte de como estan distribuidos los cultivos en todo el país. 

Entonces en este analisis revisaremos como México influye en la distribución de los cultivos. Y por consecuencia en la producción agricola. 

Recorreremos las distintas etapas del analisis exploratorio de datos.
## Ingesta de Datos

Para revisar la producción agricola de México partiremos de 3 bloques.

* La producción histórica.
* EL Clima.
* El Suelo.

### La producción historica. 
La distribución actual es la evolución a partir de las distribuciones pasadas. Entonces, como fuente principal, usaremos el portal de Datos Abiertos de la Dirección General del Sistema de Información Agroalimentaria y Pesquera (DGSIAP).

Para la descarga realizaremos un Webscraping a la pagina para obtener los enlaces para descargar los conjuntos de datos y el diccionario de datos.

Nuestro analisis del conjunto de los datos del DGSIAP esta conformado por la producción agrícola a nivel municipal desde 2003 hasta 2025 y su diccionario de datos respectivo.


### El Clima.

Una zona agricola se define a partir de las condiciones climaticas para elegir el cultivo más adecuado. Por lo general, los datos climaticos se obtiene de una API. Se plantearon varias opciones como OpenMeteo y WeatherAPI pero al final se escogio la API proporcionada por el portal NASAPOWER.

Considerando todas las variables que ofrece la API decidimos concentrarnos en las más directas.

* La precipitación (corregida por la API)
* La temeperatura media.

Estas variables fueron recopiladas sobre las zonas agricolas definidas durante el preprocesamiento de los datos desde 2002 hasta el 2026.



### El Suelo.
De forma similar que el clima, conocer el suelo es fundamental para elegir el cultivo más adecuado. El suelo posee dos caracterizaciones distintas.

La idea base es la composición del suelo. Revisar sus propiedades fisicas y quimicas. Esto se encuentra en los mapas de edafología proporcionado por el INEGI. Luego, tenemos el uso del suelo. Como México define zonas agricolas para ciertos tipos de cultivo. Esto último se obtiene de dos ubicaciones

* Mapas de Carta de Uso de Suelo y Vegetación de INEGI.
* Proyecto internacional MAPBIOMAS.

Los Mapas proporcionados por el INEGI se obtiene a partir de Webscraping a su plataforma de mapas. Mientras que los mapas de MAPBIOMAS se obtuvieron a través de la API que sostiene su tablero interactivo.

Una vez hayamos descargado las distintas fuentes de datos procedemos al preprocesamiento. Algunas de las fuentes de datos dieron problemas que se resolvieron para proceder con nuestra incognita. 

## Preprocesamiento

En esta etapa del analisis pretendemos preparar los datos para su revisión más adelante. Entonces, una de las consideraciones principales de esta etapa es *no modificar* los datos. 

### DGSIAP.

Los datos de la producción agrícola vienen en datos en formato .csv para datos por año y .xlsx para el diccionario. El diccionario, al ser tipo Excel, no presentó problemas de lectura. Sin embargo, los datos por año no pudieron leerse nomás fueron descargados.

Esto, debido al desconocimiento de la codificiación utilizada para generarlos, entonces tuvimos que usar la libreria `cchardet` para identificar el más probable y usarlo para abrirlo. Esto no garantiza dar con la codificación de origen pero fue suficiente para leer los datos sin perder información.

### NASA POWER

Los datos de la API se obtuvieron en formato json. Estos archivos deben ser integrados a un formato compatible para utilizarse durante el analisis.

Por un lado esta la fecha, que la API utiliza un formato compacto `ddmmYYYY`.

### INEGI

Para los mapas se tuvo que realizar una gestión de los tamaños. Para los interesados en reproducir y/o revisar el analisis propuesto se consideraron dos herramientas.


* Archivos precargados. Como los mapas son información publica es posible dejarlos en el repositorio para no tener que descargarlos.
* Analisis exhaustivo. Se procuró buscar los mapas con la minima información posible para reducir los tiempos de descargas.


### MAPBIOMAS

Los datos MAPBIOMAS, a diferencia del INEGI que se usaron .shp, vienen en formato .tiff. El formato IIFF es un formato de imagen utilizado para las imagenes satelites. Esto implico utilizar la libreta `rasterio`.



## Preparación

## Analisis Exploratorio de Datos

## Resultados

## Conclusiones


