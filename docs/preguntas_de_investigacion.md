# Preguntas de investigación

## Historia que queremos contar

México no necesita sembrar más territorio para producir mejor. Una parte del
crecimiento puede venir de aprovechar mejor la superficie agrícola existente:
reducir pérdidas, elevar el rendimiento donde ya existe experiencia y evaluar
intercambios parciales entre cultivos cuando el clima, el suelo y la evidencia
histórica indiquen una oportunidad.

La distribución actual no depende solamente de la aptitud ambiental. También
refleja tradición, conocimiento local, infraestructura, riego, mercado,
financiamiento y decisiones de los productores. Por eso el proyecto no busca
reemplazar cultivos de forma automática. Busca construir escenarios que ayuden
a responder:

> ¿Cómo puede México aumentar su producción agrícola esperada usando mejor la
> superficie existente, sin ignorar la estabilidad, la experiencia productiva
> ni las restricciones de cada territorio?

El relato se organiza alrededor de tres caminos complementarios:

1. **Proteger lo que ya funciona:** identificar municipios con rendimiento alto
   y estable, y evitar desplazar especializaciones productivas consolidadas.
2. **Cerrar brechas productivas:** localizar combinaciones con rendimiento o
   cosecha inferiores a los de territorios comparables y estudiar pérdidas,
   modalidad e infraestructura.
3. **Redistribuir con cautela:** simular intercambios parciales únicamente entre
   cultivos modelados y compatibles con el ciclo, la modalidad y la evidencia
   observada.

## Pregunta principal

¿Qué combinación de reducción de pérdidas, mejora del rendimiento y
redistribución parcial de cultivos podría aumentar la producción agrícola
esperada de México sin ampliar la superficie sembrada total?

## Objetivo general

Estimar el rendimiento y la producción esperada de los principales cultivos en
los municipios de México a partir de su historia productiva, clima agrícola,
suelo, ciclo y modalidad, para comparar la distribución observada con escenarios
alternativos responsables.

El objetivo no es maximizar una cifra sin restricciones. Una propuesta útil
debe conservar trazabilidad, respetar la superficie disponible, distinguir
riego de temporal, evitar extrapolaciones excesivas y mostrar incertidumbre.

## Objetivos específicos

1. Describir qué, cuánto y dónde se produce entre 2003 y 2025.
2. Identificar cultivos y municipios con rendimiento alto, estable y persistente.
3. Medir pérdidas mediante superficie siniestrada y diferencia entre superficie
   sembrada y cosechada.
4. Estudiar cómo cambian rendimiento y siniestralidad con temperatura,
   precipitación, suelo, ciclo y modalidad.
5. Entrenar modelos por cultivo con validación temporal y espacial.
6. Estimar producción potencial bajo la misma superficie disponible.
7. Construir escenarios conservador, intermedio y exploratorio de
   redistribución parcial.
8. Separar oportunidades con evidencia suficiente de combinaciones inciertas o
   fuera del dominio observado.

## Preguntas de investigación prioritarias

### Lo que México produce actualmente

1. ¿Qué estados y municipios concentran la producción, la superficie sembrada y
   la superficie cosechada?
2. ¿Qué cultivos dominan cada municipio y cómo cambia su presencia por ciclo y
   año?
3. ¿Qué especializaciones se han mantenido durante la mayor parte de
   2003–2025?
4. ¿Qué cultivos han aumentado o reducido su superficie, producción y
   rendimiento?

### Pérdidas y brechas de rendimiento

5. ¿Dónde se concentra la superficie siniestrada y qué parte ocurre bajo
   temporal o riego?
6. ¿Qué municipios tienen una diferencia persistente entre superficie sembrada
   y cosechada?
7. ¿Qué municipios obtienen rendimientos menores que territorios comparables
   para el mismo cultivo, ciclo y modalidad?
8. ¿Cuánta producción adicional sería compatible con cerrar parcialmente esas
   brechas, sin cambiar de cultivo?

### Clima, suelo y estabilidad

9. ¿Qué combinaciones de temperatura, precipitación y composición del suelo se
   observan en registros de rendimiento alto y estable?
10. ¿Cómo cambia la asociación entre lluvia, siniestralidad y rendimiento al
    separar riego y temporal?
11. ¿Qué cultivos y municipios mantienen resultados estables durante años secos
    o cálidos?
12. ¿Qué conclusiones cambian en los municipios cuyo clima se aproxima mediante
    el punto agrícola más cercano?

Estas preguntas describen asociaciones. No permiten afirmar por sí solas que
un clima o un suelo causan el rendimiento observado.

### Experiencia productiva

13. ¿Los cultivos con mayor persistencia municipal también presentan mayor
    rendimiento o estabilidad?
14. ¿Qué municipios superan sistemáticamente lo esperado por el modelo?
15. ¿Ese desempeño no explicado es compatible con conocimiento local,
    infraestructura o prácticas productivas que no aparecen en los datos?

El proyecto no mide directamente fertilización, semillas, maquinaria,
capacitación o infraestructura. Por ello, un residuo positivo del modelo será
una señal para investigar, no una prueba de mejores técnicas.

### Redistribución parcial

16. ¿En qué municipios otro cultivo modelado tendría un rendimiento esperado
    mayor que el cultivo actual bajo condiciones comparables?
17. ¿Cuánta producción adicional se estima cuando solo se permite intercambiar
    una fracción de la superficie?
18. ¿Qué cambios permanecen favorables en varios años climáticos y cuáles
    dependen de condiciones excepcionales?
19. ¿Qué propuestas conservan especializaciones históricas, perennes y
    diversidad productiva?
20. ¿Dónde la incertidumbre o la falta de antecedentes impiden proponer un
    cambio responsable?

## Hipótesis de trabajo

- **H1. Reducción de pérdidas:** una parte del aumento posible proviene de
  reducir superficie siniestrada y mejorar la conversión de superficie sembrada
  en cosechada, especialmente bajo temporal.
- **H2. Brechas productivas:** existen municipios cuyo rendimiento es inferior
  al de pares con el mismo cultivo, ciclo, modalidad y condiciones semejantes.
- **H3. Especialización eficiente:** algunas distribuciones tradicionales deben
  conservarse porque combinan rendimiento alto, estabilidad y experiencia.
- **H4. Sensibilidad diferenciada:** la respuesta a temperatura y precipitación
  cambia entre cultivos, ciclos, suelos y modalidades.
- **H5. Redistribución limitada:** intercambios parciales entre cultivos
  compatibles pueden aumentar más la producción esperada que una reconversión
  amplia sin restricciones.
- **H6. Incertidumbre espacial:** las predicciones son menos confiables cuando
  no existe historia del cultivo o las condiciones quedan fuera del rango de
  entrenamiento.

## Datos disponibles

### Agricultura

- **Fuente:** datos abiertos de la Secretaría de Agricultura.
- **Periodo:** 2003–2025.
- **Granularidad:** municipio, año, cultivo, ciclo, modalidad y unidad.
- **Cobertura integrada actual:** 825,089 registros, 2,452 municipios agrícolas
  y 385 cultivos.
- **Variables:** superficie sembrada, cosechada y siniestrada; volumen,
  rendimiento, precio medio rural y valor de producción.

### Clima agrícola

- **Fuente:** NASA POWER.
- **Periodo mensual:** 2002–2025; 2002 permite formar Otoño–Invierno de 2003.
- **Muestreo espacial:** 26,054 puntos derivados de las series históricas de Uso
  del Suelo y Vegetación de INEGI, agrupados en 634 celdas NASA POWER.
- **Integración municipal:** se promedian las celdas agrícolas distintas dentro
  de cada municipio. Los municipios sin puntos interiores utilizan el punto
  agrícola más cercano y quedan identificados para análisis de sensibilidad.
- **Cobertura nacional:** 2,106 municipios con puntos interiores y 372 con apoyo
  del punto agrícola más cercano.
- **Variables:** temperatura media y precipitación acumulada por mes y ciclo.
- **Ventanas:**
  - Otoño–Invierno: octubre–diciembre anterior y enero–marzo actual.
  - Primavera–Verano: abril–septiembre.
  - Perennes: enero–diciembre.

El clima representa mejor las zonas agrícolas que un centroide municipal, pero
continúa siendo una aproximación a escala de celda y no una medición de parcela.

### Suelo agrícola

- **Fuente edafológica:** INEGI Serie III, escala 1:250,000.
- **Cobertura agrícola:** máscaras anuales de MapBiomas México, 2002–2025.
- **Granularidad integrada:** municipio, año y máscara productiva.
- **Variables:** grupo y nombre WRB dominante, textura, porcentajes dominantes,
  diversidad, área de máscara, fuente utilizada y 29 columnas `suelo_pct_*`.
- **Respaldo:** cuando la máscara es insuficiente se utiliza la composición
  agrícola general o municipal y `suelo_fuente` conserva la trazabilidad.

### Historia productiva sin fuga temporal

Para cada municipio, cultivo, ciclo, modalidad y unidad se calculan únicamente
con años anteriores:

- cantidad de años históricos;
- rendimiento del año anterior;
- media y desviación histórica;
- coeficiente de variación histórico.

Estas variables permiten representar experiencia y estabilidad sin utilizar
información futura para predecir el presente.

## Variables que todavía faltan

El proyecto no dispone de cobertura completa sobre:

- disponibilidad, costo y concesiones de agua;
- fertilización, variedades, semillas, maquinaria y manejo de plagas;
- infraestructura de riego, almacenamiento y transporte;
- costos de producción, rentabilidad y acceso a crédito;
- demanda, contratos, cadenas de suministro y volatilidad de precios;
- pendiente, altitud de parcela y eventos extremos diarios;
- rotación, tenencia de la tierra y preferencias del productor.

Por estas ausencias, los resultados son escenarios productivos condicionados,
no planes definitivos de reconversión.

## Unidad de análisis y resultado modelado

La unidad principal es:

```text
municipio + año + cultivo + ciclo + modalidad + unidad
```

La clave geográfica es `cvegeo`. El objetivo homogéneo del modelo es:

```text
Rendimiento_modelado = Volumenproduccion / Cosechada
```

Solo se comparan cultivos con unidades compatibles. La producción esperada de
un escenario se calcula como:

```text
Producción esperada = Rendimiento esperado × Superficie asignada
```

El aumento estimado será:

```text
Ganancia esperada = Producción del escenario − Producción de referencia
```

La referencia debe usar la misma superficie, ciclo, modalidad y conjunto de
cultivos que el escenario alternativo.

## Estrategia analítica

### Línea base

- Describir producción, superficie, rendimiento, siniestros y estabilidad.
- Identificar especialización, persistencia y cultivo dominante municipal.
- Comparar condiciones observadas en registros normales y de alto rendimiento.
- Separar resultados por ciclo, modalidad y unidad.

### Modelos de rendimiento

- Entrenar un modelo independiente por cultivo elegible.
- Usar clima del ciclo, composición del suelo, máscara, modalidad, tendencia e
  historia productiva previa.
- Comparar contra una referencia simple basada en la mediana.
- Reservar años recientes y municipios completos para evaluar generalización.
- Registrar modelo, variables, métricas y metadatos en archivos versionados.

Los modelos estiman rendimiento condicionado a los datos observados. No deben
utilizarse para combinaciones alejadas del dominio de entrenamiento.

### Tres palancas para aumentar producción

#### Reducir pérdidas

Se estimará cuánto aumentaría la superficie cosechada y la producción si
municipios con alta siniestralidad se acercaran gradualmente a una referencia
comparable. Este escenario no supone que toda pérdida pueda evitarse.

#### Mejorar rendimiento donde ya existe el cultivo

Se comparará cada municipio con pares del mismo cultivo, ciclo y modalidad. La
brecha cerrable debe limitarse a valores plausibles y no al máximo observado.

#### Redistribuir parcialmente

La optimización se mantiene separada del modelo predictivo. Solo intercambia
superficie entre cultivos con modelo y bajo restricciones explícitas:

- no aumentar la superficie agrícola total;
- conservar ciclo y modalidad compatibles;
- limitar el porcentaje de superficie modificable;
- proteger perennes y especializaciones persistentes;
- mantener diversidad mínima;
- excluir predicciones con poca evidencia o alta extrapolación;
- comparar escenarios conservador, intermedio y exploratorio.

## Evaluación

El proyecto debe reportar, por cultivo y escenario:

- MAE, RMSE, R² y sesgo del rendimiento;
- desempeño en años futuros;
- desempeño en municipios reservados;
- producción observada y esperada con la misma superficie;
- ganancia absoluta y porcentual;
- superficie que cambia de cultivo;
- número de municipios afectados;
- estabilidad del resultado entre años climáticos;
- proporción de propuestas dentro del dominio observado.

Una ganancia estimada no será suficiente si el modelo no supera la línea base o
falla al generalizar espacialmente.

## Criterios para una oportunidad responsable

Una combinación municipio–cultivo se presentará como oportunidad solamente si:

1. El cultivo tiene un modelo que supera la referencia simple.
2. Existen suficientes años, municipios y observaciones comparables.
3. El clima y el suelo quedan dentro del rango observado durante entrenamiento.
4. La ventaja se mantiene en validación temporal y espacial.
5. La producción esperada mejora bajo la misma superficie.
6. El cambio es parcial y compatible con ciclo y modalidad.
7. No desplaza automáticamente una especialización histórica estable.
8. Se muestran incertidumbre, limitaciones y variables no observadas.

Cuando no se cumplan estos criterios, el resultado se etiquetará como **sin
evidencia suficiente**, no como municipio improductivo.

## Riesgos metodológicos

- **Asociación no implica causalidad:** clima, suelo y rendimiento comparten
  patrones regionales y productivos.
- **Sesgo de selección:** los cultivos ya se siembran donde productores esperan
  que funcionen; proponer zonas nuevas implica extrapolar.
- **Sesgo de supervivencia:** el rendimiento se calcula sobre superficie
  cosechada y no incorpora directamente las parcelas totalmente perdidas.
- **Variables omitidas:** agua, tecnología, infraestructura y mercado pueden
  dominar parte del resultado.
- **Escala espacial:** una media municipal de celdas agrícolas no representa
  todas las parcelas.
- **Cobertura temporal:** cambios en los registros agrícolas pueden alterar
  comparaciones nacionales.
- **Objetivo incompleto:** maximizar toneladas no equivale a maximizar valor,
  rentabilidad, nutrición, resiliencia o sostenibilidad.
- **Concentración del riesgo:** una solución demasiado especializada puede ser
  vulnerable a clima, plagas o precios.

## Productos del proyecto

1. Dataset integrado de agricultura, clima agrícola y suelo por máscara.
2. Dataset de modelado con calidad e historial sin fuga temporal.
3. Perfil productivo y de estabilidad por municipio y cultivo.
4. Modelos registrados con métricas temporales y espaciales.
5. Matriz de rendimiento y producción esperados para combinaciones soportadas.
6. Escenarios de redistribución conservador, intermedio y exploratorio.
7. Mapas de distribución observada y alternativa, nacionales y por ciclo.
8. Lista de oportunidades, especializaciones que conviene proteger y casos sin
   evidencia suficiente.

## Estructura del storytelling

1. **El reto:** aumentar producción sin ampliar automáticamente la frontera
   agrícola.
2. **Lo que México produce hoy:** distribución, ciclos, especialización y
   cambios entre 2003 y 2025.
3. **Dónde se pierde producción:** siniestros y brechas entre superficie
   sembrada y cosechada.
4. **Dónde se produce bien y de forma estable:** rendimiento, persistencia y
   experiencia.
5. **Qué condiciones acompañan el desempeño:** clima agrícola, suelo, riego y
   temporal, sin confundir asociación con causalidad.
6. **Qué puede aprender el modelo:** validación temporal, espacial e
   incertidumbre.
7. **Tres caminos para producir más:** reducir pérdidas, cerrar brechas y
   redistribuir parcialmente.
8. **Qué cambia en los escenarios:** producción esperada, superficie movida y
   municipios afectados.
9. **Qué no sabemos todavía:** agua, costos, mercado, tecnología y validación de
   campo.

## Mensaje final

El proyecto no pretende decidir qué debe sembrar cada productor. Su aportación
es mostrar, con datos reproducibles, dónde la distribución actual funciona,
dónde existen brechas y qué cambios parciales merecen estudiarse. Aumentar la
producción agrícola de México no significa sustituir indiscriminadamente la
tradición productiva: significa combinar experiencia, clima, suelo, reducción
de pérdidas y evidencia fuera de muestra para tomar mejores decisiones.
