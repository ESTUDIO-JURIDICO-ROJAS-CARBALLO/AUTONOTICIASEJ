"""
Rojas & Carballo — Bot de publicación automática en Instagram
Busca noticias legales argentinas con Claude AI y publica 1 vez por día.
"""

import os
import json
import logging
import schedule
import time
from datetime import datetime
from news_searcher import buscar_noticia_del_dia
from post_generator import generar_imagen_post
from instagram_publisher import publicar_en_instagram
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("bot.log"),
    ],
)
log = logging.getLogger(__name__)

HORA_PUBLICACION = os.getenv("HORA_PUBLICACION", "12:00")


def ejecutar_ciclo_diario():
    """Flujo completo: buscar → generar → publicar."""
    log.info("=" * 60)
    log.info(f"Iniciando ciclo diario — {datetime.now().strftime('%d/%m/%Y %H:%M')}")

    # 1. Buscar la noticia más importante del día
    log.info("Paso 1: Buscando noticias legales...")
    noticia = buscar_noticia_del_dia()
    if not noticia:
        log.error("No se encontró ninguna noticia. Abortando ciclo.")
        return

    log.info(f"Noticia seleccionada: {noticia['titulo'][:60]}...")
    log.info(f"Fuente: {noticia['fuente']} | Área: {noticia['area']}")

    # 2. Generar la imagen del post
    log.info("Paso 2: Generando imagen del post...")
    ruta_imagen = generar_imagen_post(noticia)
    if not ruta_imagen:
        log.error("Error al generar la imagen. Abortando ciclo.")
        return
    log.info(f"Imagen generada: {ruta_imagen}")

    # 3. Publicar en Instagram
    log.info("Paso 3: Publicando en Instagram...")
    resultado = publicar_en_instagram(noticia, ruta_imagen)
    if resultado:
        log.info(f"Post publicado exitosamente. ID: {resultado}")
        guardar_registro(noticia, resultado)
    else:
        log.error("Error al publicar en Instagram.")


def guardar_registro(noticia, post_id):
    """Guarda un historial de publicaciones en JSON."""
    registro_path = "historial.json"
    historial = []
    if os.path.exists(registro_path):
        with open(registro_path, "r", encoding="utf-8") as f:
            historial = json.load(f)

    historial.insert(0, {
        "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "post_id": post_id,
        "titulo": noticia["titulo"],
        "area": noticia["area"],
        "fuente": noticia["fuente"],
        "url_fuente": noticia["url"],
    })

    with open(registro_path, "w", encoding="utf-8") as f:
        json.dump(historial[:30], f, ensure_ascii=False, indent=2)

    log.info(f"Historial actualizado. Total de publicaciones: {len(historial)}")


def main():
    log.info("Bot de Rojas & Carballo iniciado.")
    log.info(f"Publicación programada todos los días a las {HORA_PUBLICACION} (hora Argentina)")

    # Validar variables de entorno
    requeridas = ["ANTHROPIC_API_KEY", "META_ACCESS_TOKEN", "INSTAGRAM_BUSINESS_ACCOUNT_ID"]
    faltantes = [k for k in requeridas if not os.getenv(k)]
    if faltantes:
        log.warning(f"Variables faltantes: {', '.join(faltantes)}")
        log.warning("El bot correrá en modo demo sin publicar realmente.")

    # Programar tarea diaria
    schedule.every().day.at(HORA_PUBLICACION).do(ejecutar_ciclo_diario)

    # Opción: ejecutar inmediatamente al iniciar (útil para prueba)
    if os.getenv("EJECUTAR_AL_INICIAR", "false").lower() == "true":
        log.info("EJECUTAR_AL_INICIAR=true — corriendo ciclo ahora mismo...")
        ejecutar_ciclo_diario()

    log.info("Esperando próxima ejecución programada...")
    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()
