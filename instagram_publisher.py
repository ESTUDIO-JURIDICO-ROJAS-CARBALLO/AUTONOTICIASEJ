"""
Módulo de publicación en Instagram usando Meta Graph API.
Requiere: Access Token de larga duración + Instagram Business Account ID.

Flujo:
  1. Subir imagen a Cloudinary (URL pública requerida por Meta)
  2. POST /media   → obtener creation_id
  3. POST /media_publish → publicar
"""

import os
import logging
import requests
import time

log = logging.getLogger(__name__)

META_API_BASE = "https://graph.facebook.com/v19.0"


def publicar_en_instagram(noticia: dict, ruta_imagen: str) -> str | None:
    """
    Publica la imagen en Instagram.
    Devuelve el ID del post publicado o None si falla.
    """
    access_token = os.getenv("META_ACCESS_TOKEN")
    account_id = os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID")

    if not access_token or not account_id:
        log.warning("Credenciales de Meta no configuradas. Simulando publicación.")
        return _simular_publicacion(noticia, ruta_imagen)

    # Paso 1: subir imagen y obtener URL pública
    url_imagen = subir_imagen_cloudinary(ruta_imagen)
    if not url_imagen:
        log.error("No se pudo obtener URL pública de la imagen.")
        return None

    # Paso 2: construir caption
    caption = _construir_caption(noticia)

    # Paso 3: crear contenedor en Instagram
    creation_id = _crear_contenedor_media(account_id, access_token, url_imagen, caption)
    if not creation_id:
        return None

    # Paso 4: publicar
    post_id = _publicar_contenedor(account_id, access_token, creation_id)
    return post_id


def _crear_contenedor_media(account_id: str, token: str, url_imagen: str, caption: str) -> str | None:
    """POST /media — crea el contenedor y devuelve creation_id."""
    url = f"{META_API_BASE}/{account_id}/media"
    payload = {
        "image_url": url_imagen,
        "caption": caption,
        "access_token": token,
    }

    try:
        log.info("Creando contenedor en Instagram Graph API...")
        r = requests.post(url, data=payload, timeout=30)
        data = r.json()

        if "id" in data:
            creation_id = data["id"]
            log.info(f"Contenedor creado: {creation_id}")
            # Esperar que Meta procese la imagen
            time.sleep(5)
            return creation_id
        else:
            log.error(f"Error de Meta API al crear contenedor: {data}")
            return None

    except requests.RequestException as e:
        log.error(f"Error de red al crear contenedor: {e}")
        return None


def _publicar_contenedor(account_id: str, token: str, creation_id: str) -> str | None:
    """POST /media_publish — publica el contenedor."""
    url = f"{META_API_BASE}/{account_id}/media_publish"
    payload = {
        "creation_id": creation_id,
        "access_token": token,
    }

    try:
        log.info("Publicando en Instagram...")
        r = requests.post(url, data=payload, timeout=30)
        data = r.json()

        if "id" in data:
            post_id = data["id"]
            log.info(f"Post publicado exitosamente. ID: {post_id}")
            return post_id
        else:
            log.error(f"Error de Meta API al publicar: {data}")
            return None

    except requests.RequestException as e:
        log.error(f"Error de red al publicar: {e}")
        return None


def subir_imagen_cloudinary(ruta_imagen: str) -> str | None:
    """
    Sube la imagen a Cloudinary y devuelve la URL pública.
    Requiere: CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET
    """
    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    api_key = os.getenv("CLOUDINARY_API_KEY")
    api_secret = os.getenv("CLOUDINARY_API_SECRET")

    if not all([cloud_name, api_key, api_secret]):
        log.warning("Cloudinary no configurado. Usando URL de placeholder para demo.")
        return "https://via.placeholder.com/1080x1080.jpg?text=Rojas+%26+Carballo"

    try:
        import cloudinary
        import cloudinary.uploader

        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret,
        )

        log.info("Subiendo imagen a Cloudinary...")
        result = cloudinary.uploader.upload(
            ruta_imagen,
            folder="rc-instagram",
            resource_type="image",
        )
        url = result.get("secure_url")
        log.info(f"Imagen subida: {url}")
        return url

    except ImportError:
        log.error("cloudinary no instalado. Ejecutá: pip install cloudinary")
        return None
    except Exception as e:
        log.error(f"Error subiendo a Cloudinary: {e}")
        return None


def _construir_caption(noticia: dict) -> str:
    """Construye el caption para el post."""
    titulo = noticia.get("titulo", "")
    descripcion = noticia.get("descripcion", "")
    url = noticia.get("url", "")
    hashtags = noticia.get("hashtags", [])

    hashtags_str = " ".join(hashtags) if hashtags else "#DerechoArgentino #Justicia"

    caption = (
        f"{titulo}\n\n"
        f"{descripcion}\n\n"
        f"🔗 Fuente: {url}\n\n"
        f"📍 Rojas & Carballo — Soluciones Jurídicas\n"
        f"Colonia Tirolesa, Córdoba\n\n"
        f"{hashtags_str}\n"
        f"#RojasYCarballo #EstudioJurídico"
    )
    return caption[:2200]  # Límite de Instagram


def _simular_publicacion(noticia: dict, ruta_imagen: str) -> str:
    """Simula la publicación cuando no hay credenciales reales."""
    caption = _construir_caption(noticia)
    log.info("=== SIMULACIÓN DE PUBLICACIÓN ===")
    log.info(f"Imagen: {ruta_imagen}")
    log.info(f"Caption:\n{caption}")
    log.info("=================================")
    return "DEMO_POST_ID_" + str(int(time.time()))
