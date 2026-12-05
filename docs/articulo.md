# Produciendo más por México.

México tiene el décimo lugar de producción agrícola a nivel internacional. La producción anual parte de como estan distribuidos los cultivos en todo el país y como su entorno afecta a la agricultura de la región. Entonces, con el fin de optimizar la producción en el futuro, revisaremos y analizaremos como México influye en la su producción agricola. Utilizando variables como la lluvia, la temperatura y las zonas agricolas en contraste de la propia producción agricola anual.

## Ingesta de Datos

Para revisar la producción agricola de México partiremos de 3 bloques.

* La producción histórica.
* EL Clima.
* El Suelo.

### La producción historica. 
La distribución actual es la evolución a partir de las distribuciones pasadas. Entonces, como fuente principal, usaremos el portal de Datos Abiertos de la Dirección General del Sistema de Información Agroalimentaria y Pesquera (DGSIAP).

Para la descarga realizaremos un Webscraping a la pagina para obtener los enlaces para descargar los conjuntos de datos y el diccionario de datos. Nuestro analisis de la producción agrícola se obtuvo del DGSIAP a nivel municipal desde 2003 hasta 2025 y su diccionario de datos respectivo.


### El Clima.

Una zona agricola se define a partir de las condiciones climaticas para elegir el cultivo más adecuado. Por lo general, los datos climaticos se obtiene de una API. Se plantearon varias opciones como OpenMeteo y WeatherAPI pero al final se escogio la API proporcionada por el portal NASAPOWER.

Considerando todas las variables que ofrece la API decidimos concentrarnos en las más directas.

* La precipitación (corregida por la API)
* La temeperatura media.

Estas variables fueron recopiladas sobre las zonas agricolas definidas durante el preprocesamiento de los datos desde 2002 hasta el 2026. Más adelante se entenderá el motivo.

### El Suelo.
De forma similar que el clima, conocer el suelo es fundamental para elegir el cultivo más adecuado. El suelo posee dos caracterizaciones distintas.

La idea base es la composición del suelo. Revisar sus propiedades fisicas y quimicas. Esto se encuentra en los mapas de edafología proporcionado por el INEGI. Luego, tenemos el uso del suelo. Como México define zonas agricolas para ciertos tipos de cultivo. Esto último se obtiene de dos ubicaciones

* Mapas de Carta de Uso de Suelo y Vegetación de INEGI.
* Proyecto internacional MAPBIOMAS.

Los Mapas proporcionados por el INEGI se obtiene a partir de Webscraping a su plataforma de mapas obteniendo 
* La Serie III de Edafologia
* Las Series I hasta la VII de los Mapas de Uso de Suelo y Vegetación
Mientras que los mapas de MAPBIOMAS se obtuvieron a través de la API que sostiene su tablero interactivo del mismo periodo que la información del DGSIAP.


Una vez hayamos descargado las distintas fuentes de datos procedemos al preprocesamiento. Algunas de las fuentes de datos dieron problemas que se resolvieron para proceder con nuestra incognita. 

## Preprocesamiento

En esta etapa del analisis pretendemos realizar una configuración mínima a los datos descargados para su revisión más adelante. Entendiendo que el objetivo principal es hacer los minimos cambios para que estos sean consultables. 

Para los datos del DGSIAO, Los datos de la producción agrícola vienen en datos en formato *.csv* para datos por año y *.xlsx* para el diccionario. El diccionario, al ser tipo Excel, no presentó problemas de lectura. Sin embargo, los datos por año no pudieron leerse nomás fueron descargados.

Esto, debido al desconocimiento de la codificiación utilizada para generarlos, entonces usanmos la libreria `cchardet` para identificar la codificación más probable y usarla para abrirlo. Esto no garantiza dar con la codificación de origen pero en nuestro caso fue suficiente para leer los datos sin perder información.

Los datos de la API de NASA POWER se obtuvieron en formato json. Los parámetros seleccionados por cada dia dentro de nuestro perioodo de interés y por cada punto (longitud, latitud) de intéres. Por su naturaleza no requirieron algun proceso para su uso más alla de adepatar la descarga a sus limites de peticiones. Más adelante veremos como estos archivos deben ser integrados a un formato compatible para utilizarse durante el analisis.

En general, los mapas de INEGI son descargados en formato *.zip* lo que implica una extracción previa de su lectura. De manera similar, os datos MAPBIOMAS vienen en formato *.tiff* El formato IIFF es un formato de imagen utilizado para las imagenes satelites. Esto implico utilizar la libreta `rasterio` para poder abrir y leer la infromación del suelo similar a los mapas de uso de Suelo y Vegetación simplificada con el beneficio de abarcar todo nuestro periodo de interés. 


## Preparación
Los datos descargados con la preparación minima son lo que consideramos los datos crudos (`raw`). Datos que pueden leerse pero requieren un proceso para extraer información relevante para responder nuestras preguntas. Entonces seguiremos algunos pasos para preparar nuestros conjuntos de datos para indagar en la producción agrícola.


### Agrupación de los Datos
Algunas fuentes de datos crudos vienen en partes:
* DGSIAP da los datos de la producción agricola por año. 
* INEGI da los usos del suelo por series. 
* NASA POWER da los datos a partir por coordenadas geograficas (lat, lon).

Entonces, debemos agrupar las bases de datos en conjuntos historicos. Entonces agruparemos los datos agricolas en un solo conjunto de datos que abarque desde el 2003 hasta el 2025. Con la nota de que a lo largo de los años las columnas 
* Precio
* Nomcultivo
presentaron cambios de nombre que debieron ser corregidos obteniendo un conjunto de columnas homogeneo para los datos históricos.

Para los datos de INEGI, la Carta de Uso de Suelo y Vegetación, debemos hacer una selección de puntos ubicados en las zonas geograficas que reportan como agrícolas. El proceso de selección se realizó de forma iterativa, tomando los puntos de la primer serie, la serie I. Y en cada cambio de Serie se descartan los puntos que esten demasiado cerca de puntos ya seleccionados (Acordada 9 Km) y se agregan los restantes. Realizando estó de forma iterativa hasta la Serie VII (Ya se publico la Serie VIII pero no fue considerada) obtenemos el conjunto de datos agricolas que usará la API de NASA POWER más adelante para obtener los datos climmaticos.

Los datos meteoreoloficos, también conocidos como datos climaticos, tenemos dos guias principales: La ubicación y las fecha de registro del parámetro. Obteniendo un conjunto de datos que muestre la temperatura media y la precipitación corrgedia para cada ubicación en nuestro conjunto de zonas agrícolas de forma diaria, mensual y anual. 

Los datos de MAPBIOMAS y los de Edafología requeriran un procesamiento que se tiene que considerar más adelante. Con ello ya tenemos los primeros 2 productos.

* Producción Agricola Histórica.
* Clima de México por dia, mes y año para cada punto de interés.

Agregamos que MAPBIOMAS también dio la información por año. Pero no requerimos realizar un conjunto historico de MAPBIOMAS ya que su función principal es complementar la información de los mapas de Uso de Suelo y Vegetación de INEGI. 

### Calidad de Datos

La Calidad de Datos consiste en definir la estructura de los datos que vamos a utilizar. Además, de reglas que los datos crudos deben obdedecer. Todo lo anterior para estar al pendiente de cualquier cambio inesperado en los datos y asegurarnos que datos nuevos no dañen los pasos siguientes. A pesar de que la Calidad de Datos viene narrada despues de la preparación minima, esté es un proceso que comienza desde la descarga. 

Nuestra estrucutura comienza con el versionado de datos. Al no contar con un versionado de datos, el dia de ejecución y/o presentación de resultados debemos almacenar los registros relevantes de cada fuente

* En DGSIAP registramos el número de filas por año. 
* En NASA POWER registramos el numero de archivos solicitados a la API.
* En Edafología y Uso de Suelo y Vegetación se almacenan las series consideradas. 
* En MAPBIOMAS los años considerados para la construcción de zonas agricolas.

Todo lo anterior, con la finalidad de avisar al interesado en reproducir nuestro analisis si nuestra descarga prográmatica dio datos distintos a los usados en esta investigación, ya sea por algun fallo de conexión perdiendo datos o la creación de nuevos datos que la descarga prográmatica agrego (Como la Serie VIII del Mapa de Uso de Suelo y Vegetación que fue omitida de forma consciente)

Después de esto, vimos la primer señal de estructura de nuestros datos en la sección de "Agrupación de Datos" definiendo las columnas de los datos históricos de DGSIAP a partir de su Diccionario de Datos. En general, la estructura y reglas de los conjuntos de datos provienen principalmente de sus diccionarios de datos. Por ejemplo, para la producción agrícola del DGISAP se revisaron

* Las hectareas Sembrada, Cosechada y Sinestrada
    * Hectareas Sinestrada solo en cultivos anuales.
    * Consistencia, esto es Cosechada + Sinestrada = Sembrada
* Volumen de producción
    * Consistencia con respecto a las hectáreas cosechadas.
* Unicidad de Claves.
    * Idmunicipio
    * Idcultivo

La estructura y reglas de cada conjunto de datos fue verificada usando `panderas`. Para consultar los lineamientos completos puede revisar el archivo `src/proyecto_agronomia/validation.py` en el repositorio de referencia. 

### Integración de los Datos.
Los datos ya fueron revisados y presentaron fallas que requieren revisión y comentarios que se realizaran al momento de utilizarlos y problemas, como los de unividad, que se resolveran en este apartado. La integración de datos consiste en definir una estructura (construida a partir de la estructura de calidad de datos) para facilitar la extracción de información relevante para una visualización directa y un procesamiento para responder preguntas asociadas nuevas.

Lo primero en realizar es la normaliación. Resolver los problema de unicidad vistos en la sección de Calidad de Datos ya que, de forma similar que ocurrió con las columnas de los datos agrícolas, es necesario que los identificadores como Idcultivo, Idmunicipio correspondan a unicamente 1 valor, en este caso a un solo nombre de cultivo y de municipio respectivamente. Como comentamos, problemas de valores, como los de las hectáreas en los datos agricolas no pueden "resolverse" y deberán ser considerados en el analisis exploratorio y en su respectiva interpretación. 

La integración principal consiste en la relación de variables. Notemos que los datos nos permiten obtener de cada municipio
* En que año, Que, Como se sembró algun cultivo. DGSIAP
* Temperatura media y precipitación en diversos puntos relevantes. NASA POWER.
* Composición y Uso del Suelo. INEGI, MAPBIOMAS.

Entonces, creamos una estructura que conecte todas nuestras fuentes de datos con la clave única del municipio (CVEGEO en el mapa municipal del país) obteniendo de forma directa un panorama general de cada municipio. Que usaremos más adelante para revisar los municpios más adecuados para cada cultivo de interés. Es imporante señalar, que durante el EDA esta estructura puede cambiar, por ejemplo, usando los cultivos como identificadores para obtener los municipios con mayor producción, Sin embargo, la función principal de esta integración es dar una base facil de manejar durante el EDA. 

Una vez la estructura este construida falta hacer las conexiones. En el caso del DGSIAP y NASA POWER no hay complicaciones debido a que abarcan todo el periodo de interés (2003 a 2025). Edafologia se asume la distribución del suelo de la Serie III durante todos los años. Sin embargo, para el caso de las zonas agrícolas nos interesamos en seguir su evolución desde 2003 hasta 2025. Para ello se utilizó el procedimiento de construcción visto en Agrupación de Datos pero esto solo llega hasta 2018, entonces usamos MAPBIOMAS para extender la validez de los puntos hasta 2026.

Finalmente, el agregado de datos adicionales. Durante la etapa de Calidad de los Datos notamos que el periodo del clima relevante se extiende a 2002 y a 2026. ESto por los cultivos que se producen en el ciclo Otoño-Invierno que por lo general abarca desde Octubre hasta Matzo del próximo año.  

Con todo lo anterior, sentamos la base para realizar el Analisis Exploratorio de Datos  

## Analisis Exploratorio de Datos
En Analisis Exploratorio de Datos o EDA (por sus siglas en ingles) consiste en indagar en los datos en su forma más limpia o datos tudy (Los datos integrados) para entender el fenomenos de interés, en nuestro caso la distribución de los cultivos en México. 

Como mencionamos durante la introducción. La producción agrícola actual y futura depende de 3 bloques

* La producción agrícola histórica
* El Clima.
* El Suelo.

Entonces comenzaremos con un analisis de la dinámica del clima y del suelo en Méxivo. 

### Clima en México.

El clima se obtiene de forma diaria sobre las zonas agrícolas. Sin embargo, la producción agricola entrega la producción por año (en el caso de los perennes) y por ciclo productivo (Otoño-Invierno, Primavera Verano) entonces revisaremos la temperatura y la precipitación por ciclo productuvo desde 2003 hasta 2025.

![Temperatura media por ciclo productuvo](../reports/figures/eda_inicial_hist_temperatura_ciclo.png)

En la gráfica superior vemos que en los 3 ciclos (Otoño-Invierno, Primavera-Verano y Perennes) la mayoria de municipios se encuentra por lo general entre los 15 a 25 grados centigrados. 

![Lluvia por mes](../reports/figures/eda_inicial_box_precipitacion_mensual.png)

Luego, por el lado de la precipitación vemos que los meses mas lluviosos durante el periodo fueron Junio, Julio, Agosto y Septiembre correspondiendo al periodo Primavera-Verano. Presintiendo que los cultivos dentro de ese periodo requieren más agua que los del periodo Otoño-Invierno. Esto no nos dice nada de los cultivos Perennes ya que no se indica el mes de recolección. 

### El Suelo para Agricultura.

Los datos del suelo fueron recopilados con base a las zonas agricolas definidas por INEGI y MAPBIOMAS otorgando una perspectiva del suelo donde se posan los cultivos.

![Suelo Dominante](../reports/figures/eda_inicial_barras_suelo_dominante.png)

La figura anterior nos muestra que el Vertisol es el suelo dominante en zonas agricolas pero no es tan abundante a nivel nacional. Mostrando que las zonas agricolas estan restrinida en pocos tipos de suelo. Incentivando a la posible optimización de las cosechas. 

LO anterior se respalda con la siguiente gráfica. Donde vemos que en los tipo de zona agricola reportada por MAPBIOMAS el 60% de área se encuentra en 5 tipos de suelo. Siendo Vertisol y Phaeozem los principales.

![Distribución de Zonas Agricolas a nivel Suelo](../reports/figures/eda_inicial_heatmap_composicion_suelo.png)


## Resultados

Despues de explorar las variables principales.

* Temperatura Media.
* Precipiración.
* Suelo Dominante.

Obtuvimos algunas nociones de la agricultura en el pais
* Por lo general, a lo largo de los años se mantuvieron temperaturas entre 15 y 25 grados centigrados. 
* Los suelos dominantes en zonas agricolas fueron Vertisol y Phaeozem y un poco más del 60% se encuentea en 5 tipos de suelo. Lo que sus distribuciones en el país podrian darnos una idea del máximo teórico de hectareas de tierra fertil. 

Sin embargo, aun queda la parte principal. Verificar si las variables escogidas son relevanres para la producción agrícola. Para ello revisaremos la relación entre las hectáreas sinestradas y la lluvia. 

En la exploración se reviso la distribución de la precipitación por mes durante los 25 años (2002 a 2026) agrupando todos los municipios. Ahora considere la variación de la precipitación municipal como 

$$
    \rho_m(y) = \eta-\eta_m(y),
$$

donde $\rho_m$ es la variación por municipio, $\eta_m$ es la precipitación promedio por municipio y $\eta$ es el promedio por zona agricola durante todo el periodo. Aplicando eso sobre la precipitación obtenemos la siguiente gráfica

![Variación de LLuvia](../reports/figures/eda_inicial_anomalia_precipitacion_anual.png)

Viendo que hubo años con disminución considerable de la lluvia esperada en el pais. Indicando posiblemente años con sequia. Cruzando esto con las hectáreas Sinestradas por Modalidad de Cultivo (Riego y Temporal) obtenemos la primera relación de interés

![Sinestrado con LLuvia](../reports/figures/eda_inicial_siniestralidad_vs_precipitacion.png)


Observamos como los años con menos precipitación aumento de forma considerable y consistente las hectareas Sinestradas de los cultivos con Modalidad de Riego Temporal, mientras que el Riego pudo sobrellevar mejor la situación, aunque no se libro de un aumento en 2011. 

Por otro lado, la temperatura no presentó un impacto directo en la producción agrícula. 

![Rendimiento con Temperatura](../reports/figures/eda_inicial_rendimiento_vs_temperatura.png)

Observando que el rendimiento no se vio afectado por la temperatura en ninguna de las dos modalidades.

## Conclusiones

La producción agricola es una medición complicada de explicar a profundidad. Detalles como el propio peso de la producción agrícola puede influir en los resultados. Cosechar cultivos de mayor peso aumenta la producción anual sin realmente haber aprovechado el entorno. Sin embargo, el analisis obtuvo elementos relevantes como el impacto de la lluvia y el impacto inesperado de la temperatura.

La producción agrícola si es afectada por su entorno. Observamos como la falta de lluvia dentro de margenes considerables perjudica a la producción a través de las hectáreas siniestradas. Retomando el ejemplo, perder hectareas de cultivos con alto volumen de producción histórico afectaría fuertemente la producción anual. Sin embargo, la temperatura no tuvo impacto significativo en el rendimiento. Cuando se esperaba un impacto negativo al rendimiento por cultivo temporal al ser mas sensible a las condiciones climaticas, como en su caso fue la lluvia con las hectareas sinestradas. 

Cabe mencionar que el analisis se centró en el entorno promedio. Al considerar la temperatura media del municipio y a nivel nacional suavizó el imapacto de lugares deserticos como el norte del pais rendimiento. Además que al trabajar con el rendimiento relativo se pierde información del impacto climático a nivel cultivo y señalar los municipios/estados con mejores rendimientos. Para esta situación se dejo el archivo `reports\eda_condiciones_cultivo.html` donde se puede revisar a nivel cultivo la temperatura, lluvia adecuada para su producción óptima. Dando pie a un analisis más extenso de distribuciones de coseña a nivel nacional.

Finalmente, este articulo esta basado en el proyecto "proyecto agronomia" en https://github.com/MCDagro3/proyecto_agronomia. Además, esté articulo esta enfocado en ek analísis técnico de las variables que impactan a la producción agrícola. Para un analisis más general, considerando factores adicionales persistencia de los cultivos con el pasar de los años o más profundidad en el impacto de la lluvia en las hectareás sinestradas se invita a consultar la pagina asociada al proyecto https://mcdagro3.github.io/proyecto_agronomia/.


## Fuentes
### Fuentes de Datos 

DGSIAP, 2026, https://nube.agricultura.gob.mx/datosAbiertos/Agricola.php, Datos descargados en Noviembre de 2026.

NASA , 2026, https://power.larc.nasa.gov/api/pages/, Datos descargados en Noviembre de 2026.

INEGI, 2026, https://www.inegi.org.mx/app/mapas/, Datos descargados en Noviembre de 2026.

MAPBIOMAS, 2026, https://mexico.mapbiomas.org/, Datos descargados en Noviembre de 2026.

