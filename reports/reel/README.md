# Reel del proyecto Agronomía

Genera un anuncio visual vertical de 36 segundos con una narrativa completamente
en pixel art. Está diseñado para funcionar sin voz y recibir música desde la
biblioteca de Instagram. Comunica los hallazgos de forma accesible y dirige a la
historia web, donde se encuentran las visualizaciones y el análisis completo.

## Preparar el entorno

Desde el entorno virtual del proyecto:

```powershell
pip install "moviepy>=2.2.1" "imageio-ffmpeg>=0.6.0"
```

MoviePy usa FFmpeg para codificar el MP4. `imageio-ffmpeg` proporciona un binario
compatible cuando FFmpeg no está instalado globalmente.

## Generar las animaciones de pixel art

En Windows, desde la raíz del repositorio:

```powershell
powershell -ExecutionPolicy Bypass -File reports/reel/generar_gifs_pixel_art.ps1
```

Para regenerar únicamente una escena durante una revisión:

```powershell
powershell -ExecutionPolicy Bypass -File reports/reel/generar_gifs_pixel_art.ps1 `
  -Only escala_mexico_pixel
```

El script crea nueve animaciones: gancho agrícola, escala nacional, fuentes de
datos, ciclos productivos, concentración de la producción, lluvia, crecimiento,
sequía y visita a la historia web. Dibuja sobre una cuadrícula de 180 × 320 y la
escala por vecino más cercano a 1080 × 1920. Cada GIF dura 6 segundos a 20 FPS,
una cadencia compatible con la precisión temporal del formato GIF. No descarga
recursos externos.

La escena nacional rasteriza en pixel art el contorno real de los 32 estados
desde `data/interim/inegi/estados_mexico_inegi.geojson`. Si ese archivo todavía
no existe, utiliza una silueta simplificada de respaldo.

## Generar un borrador silencioso

```powershell
python reports/reel/generar_reel.py --sin-voz --borrador `
  --salida reports/reel/output/reel_borrador.mp4
```

El borrador utiliza 540 × 960 y un ajuste rápido para revisar ritmo y textos.
Los textos también se rasterizan y escalan sin suavizado para conservar el
lenguaje pixel art.

## Música para Instagram

El montaje sigue los puntos de corte definidos en `guion_musical.md`. Se
recomienda una pista cercana a 120 BPM y colocar su primer golpe fuerte en el
segundo cero. La música se agrega al publicar en Instagram; no se almacena en el
repositorio.

## Voz retro opcional

`guion_voz_loquendo.txt` contiene una versión breve, humorística y sincronizable
con las ocho escenas. Puede utilizarse como entrada de un sintetizador de voz
con licencia y editarse sin modificar el guion visual.

Para generar una voz mexicana con textura retro desde el repositorio:

```powershell
pip install "edge-tts>=7.4.2"
python reports/reel/generar_voz_retro.py
python reports/reel/generar_reel.py `
  --salida reports/reel/output/reel_loquendo.mp4
```

La síntesis requiere internet. El script utiliza por defecto
`es-MX-JorgeNeural`, limita la duración a 35.5 segundos y guarda el resultado en
`audio/voz.mp3`. No reproduce ni distribuye una voz propietaria de Loquendo.

## Voz grabada desde Instagram

`guion_voz_celular.txt` contiene una narración sencilla dividida según los ocho
cortes del reel. Está pensada para grabarse directamente con la herramienta de
voz en off del editor de Instagram.

## Generar la pieza final

```powershell
python reports/reel/generar_reel.py --sin-voz
```

La salida queda en `output/reel_agronomia.mp4`, con resolución 1080 × 1920,
30 FPS y video H.264. El archivo se mantiene sin audio para elegir la música al
momento de publicarlo.

## Modificar el ritmo

`guion.json` contiene cada escena, duración, título y subtítulo. La
suma de las escenas debe permanecer en 60 segundos o menos.

## Zonas seguras

Los textos evitan los extremos superior e inferior porque la interfaz de Reels
coloca controles y descripciones sobre esas áreas.
