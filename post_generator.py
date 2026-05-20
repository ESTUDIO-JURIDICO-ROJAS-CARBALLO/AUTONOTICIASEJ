"""
Generador de imágenes para posts de Instagram.
Crea una imagen cuadrada 1080x1080 con el diseño de Rojas & Carballo.
"""

import os
import logging
import textwrap
from datetime import datetime
from pathlib import Path

log = logging.getLogger(__name__)

# Colores del estudio
COLOR_VINO = (139, 26, 74)        # #8B1A4A — color principal
COLOR_VINO_CLARO = (194, 24, 91)  # #C2185B — acento RC
COLOR_OSCURO = (26, 26, 46)       # #1a1a2e — fondo oscuro
COLOR_MEDIO = (45, 27, 61)        # #2d1b3d — fondo medio
COLOR_BLANCO = (255, 255, 255)
COLOR_BLANCO_70 = (255, 255, 255, 179)   # blanco 70% opacidad
COLOR_ROSA = (232, 160, 192)       # #e8a0c0 — acento rosa claro
COLOR_GRIS_CLARO = (245, 232, 239) # fondo alternativo claro


def generar_imagen_post(noticia: dict, tema: str = "oscuro") -> str | None:
    """
    Genera la imagen cuadrada 1080x1080 del post.
    Devuelve la ruta del archivo generado, o None si falla.
    """
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        log.error("Pillow no instalado. Ejecutá: pip install Pillow")
        return None

    try:
        ancho, alto = 1080, 1080
        img = Image.new("RGB", (ancho, alto), COLOR_OSCURO)
        draw = ImageDraw.Draw(img, "RGBA")

        if tema == "oscuro":
            _dibujar_fondo_oscuro(draw, ancho, alto)
        else:
            _dibujar_fondo_claro(draw, ancho, alto)

        _dibujar_logo_rc(draw, ancho, alto, tema)
        _dibujar_linea_divisora(draw, ancho, alto, tema)
        _dibujar_area_tag(draw, ancho, alto, noticia.get("area", "LEGAL"), tema)
        _dibujar_titular(draw, ancho, alto, noticia.get("titulo", ""), tema)
        _dibujar_descripcion(draw, ancho, alto, noticia.get("descripcion", ""), tema)
        _dibujar_fuente(draw, ancho, alto, noticia.get("fuente", ""), tema)
        _dibujar_footer(draw, ancho, alto, tema)

        # Guardar
        carpeta = Path("posts_generados")
        carpeta.mkdir(exist_ok=True)
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta = carpeta / f"post_{fecha}.jpg"
        img.save(str(ruta), "JPEG", quality=95, optimize=True)

        log.info(f"Imagen guardada: {ruta} ({ruta.stat().st_size // 1024} KB)")
        return str(ruta)

    except Exception as e:
        log.error(f"Error generando imagen: {e}")
        return None


def _dibujar_fondo_oscuro(draw, w, h):
    """Fondo degradado oscuro simulado con rectángulos."""
    draw.rectangle([0, 0, w, h], fill=COLOR_OSCURO)
    # Franja lateral izquierda sutil
    draw.rectangle([0, 0, 6, h], fill=COLOR_VINO)
    # Bloque inferior vino
    draw.rectangle([0, h - 120, w, h], fill=(20, 10, 30))


def _dibujar_fondo_claro(draw, w, h):
    """Fondo claro rosado."""
    draw.rectangle([0, 0, w, h], fill=COLOR_GRIS_CLARO)
    draw.rectangle([0, 0, 6, h], fill=COLOR_VINO)
    draw.rectangle([0, h - 120, w, h], fill=(225, 210, 220))


def _get_font(size: int, bold: bool = False):
    """Carga fuente. Usa DejaVu si está disponible, si no default."""
    try:
        from PIL import ImageFont
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
        for path in font_paths:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()
    except Exception:
        from PIL import ImageFont
        return ImageFont.load_default()


def _centrar_x(draw, texto, font, w):
    """Devuelve x para centrar texto."""
    bbox = draw.textbbox((0, 0), texto, font=font)
    tw = bbox[2] - bbox[0]
    return (w - tw) // 2


def _dibujar_logo_rc(draw, w, h, tema):
    """Dibuja el monograma RC grande."""
    color_rc = COLOR_VINO_CLARO if tema == "oscuro" else COLOR_VINO
    font_rc = _get_font(140, bold=True)
    x = _centrar_x(draw, "RC", font_rc, w)
    draw.text((x, 80), "RC", font=font_rc, fill=color_rc)

    # Subtítulo del logo
    font_sub = _get_font(22)
    color_sub = (200, 200, 200) if tema == "oscuro" else (100, 80, 90)
    txt = "ROJAS & CARBALLO · SOLUCIONES JURÍDICAS"
    x2 = _centrar_x(draw, txt, font_sub, w)
    draw.text((x2, 235), txt, font=font_sub, fill=color_sub)


def _dibujar_linea_divisora(draw, w, h, tema):
    color = (255, 255, 255, 60) if tema == "oscuro" else (139, 26, 74, 80)
    draw.rectangle([(w // 2 - 70, 275), (w // 2 + 70, 277)], fill=color)


def _dibujar_area_tag(draw, w, h, area, tema):
    color = COLOR_ROSA if tema == "oscuro" else COLOR_VINO
    font = _get_font(28, bold=True)
    txt = f"⚖  {area}"
    x = _centrar_x(draw, txt, font, w)
    draw.text((x, 300), txt, font=font, fill=color)


def _dibujar_titular(draw, w, h, titular, tema):
    color = COLOR_BLANCO if tema == "oscuro" else COLOR_OSCURO
    font = _get_font(48, bold=True)
    margen = 80
    ancho_texto = w - (margen * 2)

    lineas = textwrap.wrap(titular, width=28)[:4]
    y = 380
    for linea in lineas:
        x = _centrar_x(draw, linea, font, w)
        draw.text((x, y), linea, font=font, fill=color)
        y += 60


def _dibujar_descripcion(draw, w, h, desc, tema):
    color = (200, 200, 200) if tema == "oscuro" else (80, 60, 70)
    font = _get_font(32)
    lineas = textwrap.wrap(desc, width=38)[:5]
    y = 650
    for linea in lineas:
        x = _centrar_x(draw, linea, font, w)
        draw.text((x, y), linea, font=font, fill=color)
        y += 44


def _dibujar_fuente(draw, w, h, fuente, tema):
    color = COLOR_ROSA if tema == "oscuro" else COLOR_VINO
    font = _get_font(26)
    txt = f"🔗  Fuente: {fuente.upper()}"
    x = _centrar_x(draw, txt, font, w)
    draw.text((x, h - 160), txt, font=font, fill=color)


def _dibujar_footer(draw, w, h, tema):
    """Franja inferior con nombre del estudio."""
    color_texto = (180, 180, 180) if tema == "oscuro" else (100, 80, 90)
    font = _get_font(24)
    txt = "@estudiojuridicorojascarballo · Colonia Tirolesa, Córdoba"
    x = _centrar_x(draw, txt, font, w)
    draw.text((x, h - 60), txt, font=font, fill=color_texto)
