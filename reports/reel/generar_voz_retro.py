"""Genera una narración española con estética retro para el reel.

Usa el servicio en línea de Microsoft Edge mediante ``edge-tts`` y aplica un
filtro de banda limitada con FFmpeg. No intenta reproducir una voz propietaria
de Loquendo; busca una textura nostálgica similar a los TTS de YouTube clásico.
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
import re
import subprocess
import tempfile

import edge_tts
import imageio_ffmpeg


REEL_DIR = Path(__file__).resolve().parent
DEFAULT_TEXT = REEL_DIR / "guion_voz_loquendo.txt"
DEFAULT_OUTPUT = REEL_DIR / "audio" / "voz.mp3"
DURATION_PATTERN = re.compile(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--texto", type=Path, default=DEFAULT_TEXT)
    parser.add_argument("--salida", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--voz", default="es-MX-JorgeNeural")
    parser.add_argument("--velocidad", default="+18%")
    parser.add_argument("--tono", default="-6Hz")
    parser.add_argument("--duracion-maxima", type=float, default=35.5)
    return parser.parse_args()


def media_duration(ffmpeg: str, path: Path) -> float:
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path)],
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="replace",
    )
    match = DURATION_PATTERN.search(result.stderr)
    if not match:
        raise RuntimeError(f"No fue posible obtener la duración de {path}")
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


async def synthesize(text: str, path: Path, voice: str, rate: str, pitch: str) -> None:
    communication = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch,
    )
    await communication.save(str(path))


def apply_retro_filter(
    ffmpeg: str,
    source: Path,
    output: Path,
    source_duration: float,
    target_duration: float,
) -> None:
    # Solo acelera cuando hace falta; nunca alarga silencios artificialmente.
    tempo = max(1.0, source_duration / target_duration)
    if tempo > 2.0:
        raise ValueError(f"La voz requiere una aceleración excesiva: {tempo:.2f}x")
    audio_filter = (
        f"atempo={tempo:.5f},aresample=22050,highpass=f=160,lowpass=f=4800,"
        "acompressor=threshold=0.12:ratio=3:attack=5:release=80,volume=1.15"
    )
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(source),
            "-af",
            audio_filter,
            "-codec:a",
            "libmp3lame",
            "-q:a",
            "2",
            str(output),
        ],
        check=True,
    )


def main() -> None:
    args = parse_args()
    if not args.texto.exists():
        raise FileNotFoundError(f"No se encontró el guion: {args.texto}")
    text = args.texto.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError("El guion de voz está vacío.")

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix="agro_voz_") as temp_dir:
        raw_audio = Path(temp_dir) / "voz_sintetizada.mp3"
        print(f"Sintetizando con {args.voz}...")
        asyncio.run(synthesize(text, raw_audio, args.voz, args.velocidad, args.tono))
        raw_duration = media_duration(ffmpeg, raw_audio)
        apply_retro_filter(
            ffmpeg,
            raw_audio,
            args.salida,
            raw_duration,
            args.duracion_maxima,
        )

    final_duration = media_duration(ffmpeg, args.salida)
    print(f"Voz generada: {args.salida.resolve()}")
    print(f"Duración: {final_duration:.2f} s · voz: {args.voz}")


if __name__ == "__main__":
    main()
