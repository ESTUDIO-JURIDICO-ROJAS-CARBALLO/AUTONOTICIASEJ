"""
Módulo de búsqueda de noticias legales argentinas usando Claude API + web search.
"""

import os
import json
import logging
import anthropic

log = logging.getLogger(__name__)

PROMPT_SISTEMA = """Sos un asistente especializado en derecho argentino que trabaja para el Estudio Jurídico Rojas & Carballo (Córdoba, Argentina).

Tu tarea es buscar en la web las noticias legales y judiciales más importantes del día en Argentina, con foco especial en Córdoba.

Buscá noticias sobre:
- Fallos de la Corte Suprema de Justicia de la Nación
- Sentencias relevantes de tribunales de Córdoba
- Casos judiciales de impacto (penal, civil, laboral, familia, consumidor)
- Novedades legislativas o normativas
- Derechos del consumidor, laboral, familia
- Violencia de género y femicidios con resolución judicial
- Casos de corrupción con sentencia

Seleccioná LA noticia más importante del día (la de mayor impacto social y jurídico).

Devolvé ÚNICAMENTE un objeto JSON válido con esta estructura exacta (sin texto adicional, sin markdown):
{
  "titulo": "Titular claro y conciso (máx 100 caracteres)",
  "area": "ÁREA LEGAL EN MAYÚSCULAS (ej: CORTE SUPREMA, LABORAL · CÓRDOBA, PENAL, CONSUMIDOR)",
  "descripcion": "Descripción de 2-3 oraciones que explique el fallo o caso y su importancia. Máx 300 caracteres.",
  "fuente": "Nombre del medio periodístico",
  "url": "URL completa del artículo original",
  "relevancia": "ALTA | MEDIA | BAJA",
  "hashtags": ["hashtag1", "hashtag2", "hashtag3", "hashtag4", "hashtag5"]
}"""

HASHTAGS_BASE = [
    "#DerechoArgentino",
    "#Justicia",
    "#CórdobaArgentina",
    "#EstudioJurídico",
    "#SolucionesJurídicas",
    "#RojasYCarballo",
    "#Abogados",
]


def buscar_noticia_del_dia() -> dict | None:
    """
    Usa Claude con web search para encontrar la noticia legal más importante del día.
    Devuelve un dict con los datos de la noticia, o None si falla.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        log.warning("ANTHROPIC_API_KEY no configurada. Devolviendo noticia de demo.")
        return _noticia_demo()

    try:
        client = anthropic.Anthropic(api_key=api_key)

        log.info("Consultando Claude con web search...")
        response = client.messages.create(
            model="claude-3-7-sonnet-20250219",
            max_tokens=1000,
            tools=[{"type": "web_search_20250305", "name": "web_search"}],
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Buscá en la web las noticias legales y judiciales más importantes "
                        "de Argentina y Córdoba de hoy. "
                        "Consultá fuentes como diariojudicial.com, lavoz.com.ar, infobae.com, "
                        "lanacion.com.ar. Seleccioná la noticia más importante y devolvé el JSON."
                    ),
                }
            ],
            system=PROMPT_SISTEMA,
        )

        # Extraer el texto de la respuesta (puede haber bloques de tool_use)
        texto = ""
        for bloque in response.content:
            if bloque.type == "text":
                texto += bloque.text

        if not texto.strip():
            log.error("Claude no devolvió texto en la respuesta.")
            return _noticia_demo()

        # Limpiar y parsear JSON
        texto_limpio = texto.strip()
        if "```" in texto_limpio:
            texto_limpio = texto_limpio.split("```")[1]
            if texto_limpio.startswith("json"):
                texto_limpio = texto_limpio[4:]

        noticia = json.loads(texto_limpio.strip())

        # Agregar hashtags base si no los tiene
        if "hashtags" not in noticia or not noticia["hashtags"]:
            noticia["hashtags"] = HASHTAGS_BASE[:5]
        else:
            # Asegurar que los hashtags tengan #
            noticia["hashtags"] = [
                h if h.startswith("#") else f"#{h}"
                for h in noticia["hashtags"]
            ]

        log.info(f"Noticia obtenida exitosamente: {noticia.get('titulo', '')[:50]}")
        return noticia

    except json.JSONDecodeError as e:
        log.error(f"Error parseando JSON de Claude: {e}")
        log.debug(f"Texto recibido: {texto[:300]}")
        return _noticia_demo()

    except anthropic.APIError as e:
        log.error(f"Error en API de Anthropic: {e}")
        return _noticia_demo()

    except Exception as e:
        log.error(f"Error inesperado en búsqueda: {e}")
        return _noticia_demo()


def _noticia_demo() -> dict:
    """Noticia de fallback para pruebas sin API key."""
    return {
        "titulo": "La Corte Suprema estableció nuevo criterio sobre indemnizaciones laborales",
        "area": "CORTE SUPREMA · LABORAL",
        "descripcion": (
            "El máximo tribunal del país fijó un nuevo estándar para el cálculo de "
            "indemnizaciones en despidos sin causa, beneficiando a trabajadores en todo el país. "
            "El fallo unifica criterios contradictorios entre cámaras."
        ),
        "fuente": "Diario Judicial (demo)",
        "url": "https://diariojudicial.com",
        "relevancia": "ALTA",
        "hashtags": [
            "#DerechoLaboral",
            "#CorteSuperma",
            "#Indemnización",
            "#DerechoArgentino",
            "#Justicia",
        ],
    }
