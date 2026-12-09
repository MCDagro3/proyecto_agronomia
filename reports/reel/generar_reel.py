"""Genera el reel vertical del proyecto Agronomía.

Uso:
    python reports/reel/generar_reel.py --sin-voz
    python reports/reel/generar_reel.py --voz reports/reel/audio/voz.mp3

La composición usa MoviePy 2 y Pillow. Los textos se rasterizan con Pillow para
no depender de ImageMagick ni de servicios externos durante el render.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import textwrap
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    from moviepy import (
        AudioFileClip,
        ColorClip,
        CompositeVideoClip,
        ImageClip,
        VideoFileClip,
        concatenate_videoclips,
        vfx,
    )
except ImportError as error:  # pragma: no cover - mensaje para uso manual
    raise SystemExit(
        "Falta MoviePy. Instala las dependencias con: "
        "pip install 'moviepy>=2.2.1' 'imageio-ffmpeg>=0.6.0'"
    ) from error


REEL_DIR = Path(__file__).resolve().parent
DEFAULT_SCRIPT = REEL_DIR / "guion.json"
DEFAULT_OUTPUT = REEL_DIR / "output" / "reel_agronomia.mp4"
DEFAULT_VOICE = REEL_DIR / "audio" / "voz.mp3"

WIDTH = 1080
HEIGHT = 1920
FPS = 30
SAFE_X = 78
TOP_SAFE = 180
BOTTOM_SAFE = 250

BACKGROUND = (9, 43, 36)
PAPER = (247, 244, 235)
WHITE = (255, 254, 249)
MUTED = (209, 225, 218)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guion", type=Path, default=DEFAULT_SCRIPT)
    parser.add_argument("--salida", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--voz", type=Path, default=DEFAULT_VOICE)
    parser.add_argument(
        "--sin-voz",
        action="store_true",
        help="Genera un borrador silencioso aunque exista audio/voz.mp3.",
    )
    parser.add_argument("--fps", type=int, default=FPS)
    parser.add_argument(
        "--borrador",
        action="store_true",
        help="Render rápido a 540x960 para revisar ritmo y textos.",
    )
    return parser.parse_args()


def load_script(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as file:
        script = json.load(file)
    scenes = script.get("escenas", [])
    if not scenes:
        raise ValueError("El guion no contiene escenas.")
    total = sum(float(scene["duracion"]) for scene in scenes)
    if total > 60:
        raise ValueError(f"El reel dura {total:.1f} s; debe durar como máximo 60 s.")
    return script


def find_font(bold: bool = False) -> str:
    names = (
        ["consolab.ttf", "DejaVuSansMono-Bold.ttf", "seguisb.ttf"]
        if bold
        else ["consola.ttf", "DejaVuSansMono.ttf", "segoeui.ttf"]
    )
    roots = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu")]
    for root in roots:
        for name in names:
            candidate = root / name
            if candidate.exists():
                return str(candidate)
    return names[-1]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(find_font(bold=bold), size=max(6, size))


def hex_color(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def wrap_pixels(
    draw: ImageDraw.ImageDraw,
    text: str,
    selected_font: ImageFont.FreeTypeFont,
    max_width: int,
) -> str:
    paragraphs: list[str] = []
    for paragraph in text.splitlines() or [""]:
        words = paragraph.split()
        if not words:
            paragraphs.append("")
            continue
        lines: list[str] = []
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            bbox = draw.textbbox((0, 0), candidate, font=selected_font)
            if bbox[2] - bbox[0] <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
        paragraphs.append("\n".join(lines))
    return "\n".join(paragraphs)


def text_overlay(scene: dict[str, Any], scale: float = 1.0) -> np.ndarray:
    target_width, target_height = int(WIDTH * scale), int(HEIGHT * scale)
    pixelated = bool(scene.get("pixel_art"))
    render_scale = scale / 3 if pixelated else scale
    width, height = int(WIDTH * render_scale), int(HEIGHT * render_scale)
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    accent = hex_color(scene.get("acento", "#EEBC52"))
    scene_type = scene["tipo"]
    immersive = scene_type in {"foto", "texto"} or scene.get("ajuste") == "cover"

    title_font = font(int((78 if immersive else 62) * render_scale), True)
    subtitle_font = font(int(42 * render_scale), True)
    label_font = font(int(24 * render_scale), True)
    max_width = width - int(2 * SAFE_X * render_scale)

    if immersive:
        # Gradientes oscuros que preservan la lectura sobre fotografía.
        for y in range(height):
            top_alpha = int(195 * max(0, 1 - y / (height * 0.48)))
            bottom_alpha = int(180 * max(0, (y - height * 0.57) / (height * 0.43)))
            alpha = max(top_alpha, bottom_alpha)
            if scene_type == "texto":
                alpha = 80
            draw.line([(0, y), (width, y)], fill=(5, 30, 25, alpha))

    title = wrap_pixels(draw, scene["titulo"], title_font, max_width)
    subtitle = wrap_pixels(draw, scene["subtitulo"], subtitle_font, max_width)
    title_box = draw.multiline_textbbox((0, 0), title, font=title_font, spacing=int(12 * scale))
    title_height = title_box[3] - title_box[1]

    if not immersive and scene_type in {"grafica", "gif"}:
        draw.rounded_rectangle(
            (int(35 * scale), int(95 * scale), width - int(35 * scale), int(420 * scale)),
            radius=int(30 * scale),
            fill=(*BACKGROUND, 242),
        )
        title_y = int(150 * scale)
        subtitle_y = height - int(300 * scale)
        draw.rounded_rectangle(
            (
                int(40 * scale),
                subtitle_y - int(48 * scale),
                width - int(40 * scale),
                height - int(130 * scale),
            ),
            radius=int(28 * scale),
            fill=(*BACKGROUND, 235),
        )
    else:
        title_y = int(TOP_SAFE * render_scale)
        subtitle_y = height - int(510 * render_scale)

    draw.rounded_rectangle(
        (
            int(SAFE_X * render_scale),
            title_y - int(38 * render_scale),
            int((SAFE_X + 170) * render_scale),
            title_y - int(18 * render_scale),
        ),
        radius=int(10 * render_scale),
        fill=(*accent, 255),
    )
    draw.text(
        (int(SAFE_X * render_scale), title_y),
        "PROYECTO AGRONOMÍA · MÉXICO",
        font=label_font,
        fill=(*accent, 255),
    )
    draw.multiline_text(
        (int(SAFE_X * render_scale), title_y + int(55 * render_scale)),
        title,
        font=title_font,
        fill=WHITE,
        spacing=int(12 * render_scale),
    )
    draw.multiline_text(
        (int(SAFE_X * render_scale), subtitle_y),
        subtitle,
        font=subtitle_font,
        fill=MUTED,
        spacing=int(11 * render_scale),
    )
    if pixelated:
        canvas = canvas.resize((target_width, target_height), Image.Resampling.NEAREST)
    return np.asarray(canvas)


def fit_clip(clip, *, mode: str, scale: float, media_height: int | None = None):
    width, height = int(WIDTH * scale), int(HEIGHT * scale)
    source_width, source_height = clip.size
    if mode == "cover":
        factor = max(width / source_width, height / source_height)
        resized = clip.resized(factor)
        return resized.cropped(
            x_center=resized.w / 2,
            y_center=resized.h / 2,
            width=width,
            height=height,
        )

    target_width = width - int(80 * scale)
    target_height = media_height or int(1040 * scale)
    factor = min(target_width / source_width, target_height / source_height)
    return clip.resized(factor).with_position(("center", int(470 * scale)))


def scene_clip(scene: dict[str, Any], scale: float, readers: list[VideoFileClip]):
    width, height = int(WIDTH * scale), int(HEIGHT * scale)
    duration = float(scene["duracion"])
    scene_type = scene["tipo"]
    background = ColorClip((width, height), color=BACKGROUND).with_duration(duration)
    layers = [background]

    asset_name = scene.get("asset")
    if asset_name:
        asset = REEL_DIR / asset_name
        if not asset.exists():
            raise FileNotFoundError(f"No existe el recurso de la escena {scene['id']}: {asset}")
        if scene_type == "gif":
            source = VideoFileClip(str(asset), audio=False)
            readers.append(source)
            media = source.with_effects([vfx.Loop(duration=duration)]).with_duration(duration)
            media = fit_clip(
                media,
                mode=scene.get("ajuste", "contain"),
                scale=scale,
                media_height=int(1020 * scale),
            )
        else:
            media = ImageClip(str(asset)).with_duration(duration)
            mode = "cover" if scene_type == "foto" else "contain"
            media = fit_clip(media, mode=mode, scale=scale, media_height=int(1050 * scale))
        layers.append(media)

    overlay_travel = int(90 * scale)
    overlay = (
        ImageClip(text_overlay(scene, scale=scale), transparent=True)
        .with_duration(duration)
        .with_position(
            lambda t: (
                -int(overlay_travel * max(0.0, 1.0 - t / 0.24) ** 2),
                0,
            )
        )
        .with_effects([vfx.FadeIn(0.12)])
    )
    layers.append(overlay)
    composed = CompositeVideoClip(layers, size=(width, height)).with_duration(duration)
    return composed.with_effects([vfx.FadeIn(0.08), vfx.FadeOut(0.06)])


def add_voice(video, voice_path: Path):
    voice = AudioFileClip(str(voice_path))
    if voice.duration > 60:
        voice.close()
        raise ValueError(f"La narración dura {voice.duration:.1f} s; debe durar máximo 60 s.")
    if voice.duration > video.duration:
        print(
            f"Aviso: la voz dura {voice.duration:.1f} s y el video {video.duration:.1f} s; "
            "se recortará al final del video."
        )
        voice = voice.subclipped(0, video.duration)
    return video.with_audio(voice), voice


def main() -> None:
    args = parse_args()
    script = load_script(args.guion)
    scale = 0.5 if args.borrador else 1.0
    fps = min(args.fps, 24) if args.borrador else args.fps
    readers: list[VideoFileClip] = []
    scenes = []
    video = None
    voice = None
    try:
        scenes = [scene_clip(scene, scale=scale, readers=readers) for scene in script["escenas"]]
        video = concatenate_videoclips(scenes, method="compose")

        if not args.sin_voz and args.voz.exists():
            video, voice = add_voice(video, args.voz)
            print(f"Narración incorporada: {args.voz}")
        elif not args.sin_voz:
            print(f"No se encontró {args.voz}; se generará una versión silenciosa.")

        args.salida.parent.mkdir(parents=True, exist_ok=True)
        if video.duration > 60:
            raise ValueError(f"El video final dura {video.duration:.1f} s.")
        print(f"Renderizando {video.duration:.1f} s en {args.salida}...")
        video.write_videofile(
            str(args.salida),
            fps=fps,
            codec="libx264",
            audio_codec="aac" if video.audio is not None else None,
            preset="medium" if not args.borrador else "ultrafast",
            bitrate="8M" if not args.borrador else "2M",
            threads=4,
            ffmpeg_params=["-pix_fmt", "yuv420p"],
            logger="bar",
        )
    finally:
        if video is not None:
            video.close()
        if voice is not None:
            voice.close()
        for clip in scenes:
            clip.close()
        for reader in readers:
            reader.close()
    print(f"Reel generado: {args.salida.resolve()}")


if __name__ == "__main__":
    main()
